#!/usr/bin/env python3
"""
NSE Stock Price Loader - Alternative approach using yfinance.download()
"""

import os
import sys
import time
import logging
from datetime import datetime, timedelta
from typing import Optional
import pandas as pd

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database configuration
from sqlalchemy import create_engine, and_
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

# Import models
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.database.models import Stock, StockPrice


def fetch_with_download(ticker: str, years: int = 5) -> Optional[pd.DataFrame]:
    """
    Fetch price data using yfinance.download() method with various fallback options
    """
    import yfinance as yf
    
    yf_ticker = f"{ticker}.NS"
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    
    try:
        logger.info(f"Fetching {yf_ticker} ({years}Y)...")
        
        # Method 1: Direct download() call
        data = yf.download(yf_ticker, start=start_date, end=end_date, progress=False, threads=False)
        
        if data is None or data.empty:
            logger.warning(f"No data from download() for {yf_ticker}")
            
            # Method 2: Try with different date format
            data = yf.download(
                yf_ticker, 
                start=start_date.strftime("%Y-%m-%d"),
                end=end_date.strftime("%Y-%m-%d"),
                progress=False,
                threads=False
            )
        
        if data is None or data.empty:
            logger.warning(f"No data for {yf_ticker}")
            return None
        
        # Verify required columns
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        if not all(col in data.columns for col in required_cols):
            logger.warning(f"Missing required columns for {yf_ticker}")
            return None
        
        logger.info(f"✓ Fetched {len(data)} records for {ticker}")
        return data
        
    except Exception as e:
        logger.error(f"Error fetching {yf_ticker}: {str(e)}")
        return None


def load_prices_for_stock(session, ticker: str, price_data: pd.DataFrame) -> int:
    """Load price data into database for a single stock"""
    try:
        # Get stock from database
        stock = session.query(Stock).filter(
            and_(Stock.ticker == ticker, Stock.exchange == 'NSE')
        ).first()
        
        if not stock:
            logger.warning(f"Stock {ticker} not found in database")
            return 0
        
        # Reset index if needed
        if price_data.index.name == 'Date':
            price_data = price_data.reset_index()
        
        loaded_count = 0
        for idx, row in price_data.iterrows():
            try:
                # Get date
                if 'Date' in price_data.columns:
                    price_date = pd.to_datetime(row['Date']).date()
                else:
                    price_date = price_data.index[idx].date()
                
                # Check if price already exists
                existing = session.query(StockPrice).filter(
                    and_(
                        StockPrice.stock_id == stock.id,
                        StockPrice.date == price_date
                    )
                ).first()
                
                if existing:
                    continue
                
                # Create new price record
                price_record = StockPrice(
                    stock_id=stock.id,
                    date=price_date,
                    open=float(row.get('Open', 0)) if pd.notna(row.get('Open')) else 0,
                    high=float(row.get('High', 0)) if pd.notna(row.get('High')) else 0,
                    low=float(row.get('Low', 0)) if pd.notna(row.get('Low')) else 0,
                    close=float(row.get('Close', 0)) if pd.notna(row.get('Close')) else 0,
                    adj_close=float(row.get('Adj Close', row.get('Close', 0))) if pd.notna(row.get('Adj Close', row.get('Close'))) else 0,
                    volume=int(row.get('Volume', 0)) if pd.notna(row.get('Volume')) else 0
                )
                
                session.add(price_record)
                loaded_count += 1
                
            except Exception as e:
                logger.debug(f"Error processing row: {str(e)}")
                continue
        
        if loaded_count > 0:
            session.commit()
            logger.info(f"✓ Loaded {loaded_count} price records for {ticker}")
        
        return loaded_count
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error loading prices for {ticker}: {str(e)}")
        return 0


def load_prices_for_all_nse_stocks():
    """Load historical price data for all NSE stocks in database"""
    session = Session()
    
    try:
        # Get all NSE stocks without prices
        nse_stocks = session.query(Stock).filter(Stock.exchange == 'NSE').all()
        logger.info(f"Found {len(nse_stocks)} NSE stocks")
        
        total_prices = 0
        successful = 0
        failed_count = 0
        
        for idx, stock in enumerate(nse_stocks, 1):
            logger.info(f"\n[{idx}/{len(nse_stocks)}] Processing {stock.ticker}...")
            
            try:
                # Fetch price data
                price_data = fetch_with_download(stock.ticker, years=5)
                
                if price_data is not None:
                    loaded = load_prices_for_stock(session, stock.ticker, price_data)
                    if loaded > 0:
                        total_prices += loaded
                        successful += 1
                    else:
                        failed_count += 1
                else:
                    failed_count += 1
                
                # Rate limiting
                time.sleep(0.2)
                
            except Exception as e:
                failed_count += 1
                logger.error(f"Error: {str(e)}")
                time.sleep(0.5)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"SUMMARY:")
        logger.info(f"  Total stocks: {len(nse_stocks)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {failed_count}")
        logger.info(f"  Total prices loaded: {total_prices}")
        logger.info(f"  Success rate: {(successful/len(nse_stocks)*100):.1f}%")
        logger.info(f"{'='*60}")
        
    finally:
        session.close()


if __name__ == "__main__":
    logger.info("="*60)
    logger.info("NSE Stock Price Loader - Download Method")
    logger.info("="*60)
    
    load_prices_for_all_nse_stocks()
