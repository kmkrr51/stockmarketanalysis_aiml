#!/usr/bin/env python3
"""
Load real NSE stock data using nsepy library (free alternative to yfinance)
nsepy fetches directly from NSE India website
"""

import os
import sys
import time
import logging
from datetime import datetime, timedelta
from typing import Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from nsepy import get_history
except ImportError:
    logger.error("nsepy not installed. Run: pip install nsepy")
    sys.exit(1)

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


def fetch_nse_data_nsepy(ticker: str, years: int = 5) -> Optional[pd.DataFrame]:
    """
    Fetch real NSE data directly from NSE India using nsepy
    
    Args:
        ticker: Stock ticker without .NS suffix (e.g., 'INFY', 'TCS')
        years: Number of years of historical data
    
    Returns:
        DataFrame with OHLCV data or None if failed
    """
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * years)
        
        logger.info(f"Fetching real NSE data for {ticker}... ({start_date.date()} to {end_date.date()})")
        
        # Fetch from NSE directly
        data = get_history(
            symbol=ticker,
            start=start_date,
            end=end_date,
            index=False
        )
        
        if data is None or data.empty:
            logger.warning(f"No data found for {ticker}")
            return None
        
        # Rename columns to match our schema
        data.columns = data.columns.str.lower()
        
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        if not all(col in data.columns for col in required_cols):
            logger.warning(f"Missing required columns for {ticker}")
            return None
        
        # Handle 'adjclose' -> 'adj_close'
        if 'adjclose' in data.columns:
            data['adj_close'] = data['adjclose']
        elif 'close' in data.columns:
            data['adj_close'] = data['close']
        
        # Ensure date column
        if 'date' in data.columns:
            data['date'] = pd.to_datetime(data['date'])
        
        logger.info(f"✓ Fetched {len(data)} records for {ticker} from NSE")
        return data
        
    except Exception as e:
        logger.error(f"Error fetching {ticker}: {str(e)}")
        return None


def load_prices_for_stock(session, stock_id: int, ticker: str, price_data: pd.DataFrame) -> int:
    """Load price data into database for a single stock"""
    try:
        if price_data is None or price_data.empty:
            return 0
        
        loaded_count = 0
        for idx, row in price_data.iterrows():
            try:
                # Get date
                if hasattr(row, 'date'):
                    price_date = pd.to_datetime(row.get('date', row.name)).date()
                else:
                    price_date = pd.to_datetime(row.name).date()
                
                # Check if price already exists
                existing = session.query(StockPrice).filter(
                    and_(
                        StockPrice.stock_id == stock_id,
                        StockPrice.date == price_date
                    )
                ).first()
                
                if existing:
                    continue
                
                # Create new price record
                price_record = StockPrice(
                    stock_id=stock_id,
                    date=price_date,
                    open=float(row.get('open', 0)) if pd.notna(row.get('open')) else 0,
                    high=float(row.get('high', 0)) if pd.notna(row.get('high')) else 0,
                    low=float(row.get('low', 0)) if pd.notna(row.get('low')) else 0,
                    close=float(row.get('close', 0)) if pd.notna(row.get('close')) else 0,
                    adj_close=float(row.get('adj_close', row.get('close', 0))) if pd.notna(row.get('adj_close', row.get('close'))) else 0,
                    volume=int(row.get('volume', 0)) if pd.notna(row.get('volume')) else 0
                )
                
                session.add(price_record)
                loaded_count += 1
                
            except Exception as e:
                logger.debug(f"Error processing row: {str(e)}")
                continue
        
        if loaded_count > 0:
            session.commit()
            logger.info(f"✓ Loaded {loaded_count} real price records for {ticker}")
        
        return loaded_count
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error loading prices for {ticker}: {str(e)}")
        return 0


def load_real_prices_for_nse_stocks(batch_size: int = 50):
    """
    Load real NSE prices for stocks that don't have price data yet
    """
    session = Session()
    
    try:
        # Get NSE stocks without price data
        stocks_without_prices = session.query(Stock).filter(
            and_(
                Stock.exchange == 'NSE',
                ~Stock.id.in_(
                    session.query(StockPrice.stock_id).distinct()
                )
            )
        ).all()
        
        logger.info(f"Found {len(stocks_without_prices)} NSE stocks without price data")
        
        total_prices = 0
        successful = 0
        failed = 0
        failed_stocks = []
        
        for idx, stock in enumerate(stocks_without_prices, 1):
            logger.info(f"\n[{idx}/{len(stocks_without_prices)}] {stock.ticker}...")
            
            try:
                # Fetch real NSE data
                price_data = fetch_nse_data_nsepy(stock.ticker, years=5)
                
                if price_data is not None:
                    loaded = load_prices_for_stock(session, stock.id, stock.ticker, price_data)
                    if loaded > 0:
                        total_prices += loaded
                        successful += 1
                    else:
                        failed += 1
                        failed_stocks.append(stock.ticker)
                else:
                    failed += 1
                    failed_stocks.append(stock.ticker)
                
                # Rate limiting - be respectful to NSE
                time.sleep(0.5)
                
                # Progress update every 10 stocks
                if idx % 10 == 0:
                    logger.info(f"  Progress: {idx}/{len(stocks_without_prices)} - Loaded {total_prices} prices so far")
                
            except Exception as e:
                failed += 1
                failed_stocks.append(stock.ticker)
                logger.error(f"Error: {str(e)}")
                time.sleep(1)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"REAL DATA LOADING COMPLETE")
        logger.info(f"{'='*60}")
        logger.info(f"  Total stocks processed: {len(stocks_without_prices)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {failed}")
        logger.info(f"  Total prices loaded: {total_prices}")
        logger.info(f"  Success rate: {(successful/len(stocks_without_prices)*100):.1f}%")
        
        if failed_stocks and failed < 10:
            logger.info(f"  Failed stocks: {', '.join(failed_stocks)}")
        
        logger.info(f"{'='*60}")
        
        return total_prices
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return 0
    finally:
        session.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Load real NSE stock prices using nsepy")
    parser.add_argument("--batch-size", type=int, default=50, help="Batch size for processing")
    
    args = parser.parse_args()
    
    logger.info("="*60)
    logger.info("REAL NSE STOCK PRICE LOADER (nsepy)")
    logger.info("="*60)
    logger.info("Loading real data directly from NSE India")
    logger.info("="*60)
    
    load_real_prices_for_nse_stocks(batch_size=args.batch_size)
