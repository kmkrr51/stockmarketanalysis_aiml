#!/usr/bin/env python3
"""
Robust NSE Data Loader with multiple fallback methods
Tries: yfinance with better config → investpy → fallback to HTTP
"""

import os
import sys
import time
import logging
from datetime import datetime, timedelta
from typing import Optional
import warnings

warnings.filterwarnings('ignore')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from sqlalchemy import create_engine, and_
from sqlalchemy.orm import sessionmaker
import pandas as pd

DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.database.models import Stock, StockPrice


def fetch_with_yfinance_robust(ticker: str, years: int = 5) -> Optional[pd.DataFrame]:
    """
    Fetch NSE data with robust yfinance configuration
    """
    import yfinance as yf
    
    yf_ticker = f"{ticker}.NS"
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    
    try:
        logger.info(f"Fetching {yf_ticker} via yfinance (robust)...")
        
        # Create ticker with extended timeout
        stock = yf.Ticker(yf_ticker)
        
        # Try history with various configurations
        data = stock.history(start=start_date, end=end_date)
        
        if data is not None and not data.empty:
            logger.info(f"✓ Fetched {len(data)} records for {ticker}")
            return data
        else:
            logger.warning(f"No data from yfinance for {yf_ticker}")
            return None
            
    except Exception as e:
        error_msg = str(e).lower()
        
        # Check if it's a temporary/network issue vs real problem
        if 'timeout' in error_msg or 'connection' in error_msg:
            logger.warning(f"Network issue for {yf_ticker}, retrying...")
            time.sleep(2)
            try:
                stock = yf.Ticker(yf_ticker)
                data = stock.history(start=start_date, end=end_date)
                if data is not None and not data.empty:
                    logger.info(f"✓ Fetched {len(data)} records for {ticker} (retry)")
                    return data
            except:
                pass
        
        logger.error(f"yfinance failed for {yf_ticker}: {str(e)[:80]}")
        return None


def fetch_with_investpy(ticker: str, years: int = 5) -> Optional[pd.DataFrame]:
    """
    Fallback: Fetch using investpy library
    """
    try:
        import investpy
        
        logger.info(f"Fetching {ticker} via investpy...")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * years)
        
        data = investpy.stocks.get_stock_historical_data(
            stock=ticker,
            country='India',
            from_date=start_date.strftime('%d/%m/%Y'),
            to_date=end_date.strftime('%d/%m/%Y')
        )
        
        if data is not None and not data.empty:
            logger.info(f"✓ Fetched {len(data)} records for {ticker} via investpy")
            return data
        else:
            logger.warning(f"No data from investpy for {ticker}")
            return None
            
    except Exception as e:
        logger.debug(f"investpy failed for {ticker}: {str(e)[:80]}")
        return None


def load_prices_for_stock(session, stock_id: int, ticker: str, price_data: pd.DataFrame) -> int:
    """Load price data into database"""
    try:
        if price_data is None or price_data.empty:
            return 0
        
        # Normalize column names
        price_data.columns = price_data.columns.str.lower()
        
        loaded_count = 0
        for idx, row in price_data.iterrows():
            try:
                # Handle date
                if 'date' in price_data.columns:
                    price_date = pd.to_datetime(row['date']).date()
                else:
                    price_date = pd.to_datetime(idx).date() if hasattr(idx, 'date') else idx.date()
                
                # Check if exists
                existing = session.query(StockPrice).filter(
                    and_(
                        StockPrice.stock_id == stock_id,
                        StockPrice.date == price_date
                    )
                ).first()
                
                if existing:
                    continue
                
                # Get prices
                open_price = float(row.get('open', 0)) if pd.notna(row.get('open')) else 0
                high_price = float(row.get('high', 0)) if pd.notna(row.get('high')) else 0
                low_price = float(row.get('low', 0)) if pd.notna(row.get('low')) else 0
                close_price = float(row.get('close', 0)) if pd.notna(row.get('close')) else 0
                adj_close_price = float(row.get('adj close', row.get('close', 0))) if pd.notna(row.get('adj close', row.get('close'))) else 0
                volume = int(row.get('volume', 0)) if pd.notna(row.get('volume')) else 0
                
                # Create record
                price_record = StockPrice(
                    stock_id=stock_id,
                    date=price_date,
                    open=open_price,
                    high=high_price,
                    low=low_price,
                    close=close_price,
                    adj_close=adj_close_price,
                    volume=volume
                )
                
                session.add(price_record)
                loaded_count += 1
                
            except Exception as e:
                logger.debug(f"Error processing row: {str(e)[:50]}")
                continue
        
        if loaded_count > 0:
            session.commit()
            logger.info(f"✓ Loaded {loaded_count} records for {ticker}")
        
        return loaded_count
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error loading prices: {str(e)[:80]}")
        return 0


def load_real_prices():
    """Load real NSE prices with robust fallback chain"""
    session = Session()
    
    try:
        # Get stocks without price data
        stocks_without_prices = session.query(Stock).filter(
            and_(
                Stock.exchange == 'NSE',
                ~Stock.id.in_(
                    session.query(StockPrice.stock_id).distinct()
                )
            )
        ).all()
        
        logger.info(f"Found {len(stocks_without_prices)} NSE stocks without prices")
        
        total_prices = 0
        successful = 0
        failed_stocks = []
        
        for idx, stock in enumerate(stocks_without_prices, 1):
            logger.info(f"\n[{idx}/{len(stocks_without_prices)}] {stock.ticker}...")
            
            try:
                # Try yfinance first
                price_data = fetch_with_yfinance_robust(stock.ticker, years=5)
                
                # Fallback to investpy
                if price_data is None:
                    price_data = fetch_with_investpy(stock.ticker, years=5)
                
                if price_data is not None:
                    loaded = load_prices_for_stock(session, stock.id, stock.ticker, price_data)
                    if loaded > 0:
                        total_prices += loaded
                        successful += 1
                    else:
                        failed_stocks.append(stock.ticker)
                else:
                    failed_stocks.append(stock.ticker)
                    logger.warning(f"No data available for {stock.ticker}")
                
                # Rate limiting
                time.sleep(0.3)
                
                # Progress
                if idx % 10 == 0:
                    logger.info(f"Progress: {idx}/{len(stocks_without_prices)} - Loaded {total_prices} prices")
                
            except Exception as e:
                failed_stocks.append(stock.ticker)
                logger.error(f"Error: {str(e)[:80]}")
                time.sleep(0.5)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"REAL DATA LOADING SUMMARY")
        logger.info(f"{'='*60}")
        logger.info(f"  Stocks processed: {len(stocks_without_prices)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {len(failed_stocks)}")
        logger.info(f"  Total prices loaded: {total_prices}")
        logger.info(f"  Success rate: {(successful/len(stocks_without_prices)*100):.1f}%")
        logger.info(f"{'='*60}")
        
        return total_prices
        
    finally:
        session.close()


if __name__ == "__main__":
    logger.info("="*60)
    logger.info("ROBUST NSE PRICE LOADER")
    logger.info("Methods: yfinance (primary) → investpy (fallback)")
    logger.info("="*60)
    
    load_real_prices()
