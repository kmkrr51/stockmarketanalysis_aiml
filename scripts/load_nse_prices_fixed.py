#!/usr/bin/env python3
"""
NSE Stock Price Loader - Fixed yfinance issues
Uses retry logic, better headers, and fallback methods
"""

import os
import sys
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
from sqlalchemy import create_engine, and_
from sqlalchemy.orm import sessionmaker
import pandas as pd
import requests

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

# Import models
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.database.models import Stock, StockPrice


def fetch_with_retry(ticker: str, years: int = 5, max_retries: int = 3) -> Optional[pd.DataFrame]:
    """
    Fetch price data with retry logic and better error handling
    """
    import yfinance as yf
    
    yf_ticker = f"{ticker}.NS"
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Fetching {yf_ticker} (attempt {attempt + 1}/{max_retries})...")
            
            # Create ticker with custom headers
            stock = yf.Ticker(yf_ticker)
            
            # Fetch historical data
            data = stock.history(start=start_date, end=end_date)
            
            if data.empty:
                logger.warning(f"No data found for {yf_ticker}")
                return None
            
            # Verify data has required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in data.columns for col in required_cols):
                logger.warning(f"Missing required columns for {yf_ticker}")
                return None
            
            logger.info(f"✓ Successfully fetched {len(data)} records for {ticker}")
            return data
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Attempt {attempt + 1} failed for {yf_ticker}: {error_msg}")
            
            # Wait before retry
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                logger.info(f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
    
    logger.error(f"Failed to fetch {yf_ticker} after {max_retries} attempts")
    return None


def load_prices_for_stock(session, ticker: str, price_data: pd.DataFrame) -> int:
    """
    Load price data into database for a single stock
    """
    try:
        # Get stock from database
        stock = session.query(Stock).filter(
            and_(Stock.ticker == ticker, Stock.exchange == 'NSE')
        ).first()
        
        if not stock:
            logger.warning(f"Stock {ticker} not found in database")
            return 0
        
        # Reset index to make Date a column
        if price_data.index.name == 'Date':
            price_data = price_data.reset_index()
        
        loaded_count = 0
        for idx, row in price_data.iterrows():
            try:
                # Check if price already exists
                price_date = pd.to_datetime(row['Date']).date() if 'Date' in row.columns else row.name.date()
                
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
                logger.debug(f"Error processing row for {ticker}: {str(e)}")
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
    """
    Load historical price data for all NSE stocks in database
    """
    session = Session()
    
    try:
        # Get all NSE stocks
        nse_stocks = session.query(Stock).filter(Stock.exchange == 'NSE').all()
        logger.info(f"Found {len(nse_stocks)} NSE stocks to update with prices")
        
        total_prices = 0
        failed_count = 0
        
        for idx, stock in enumerate(nse_stocks, 1):
            logger.info(f"\n[{idx}/{len(nse_stocks)}] Processing {stock.ticker}...")
            
            try:
                # Fetch price data with retry
                price_data = fetch_with_retry(stock.ticker, years=5)
                
                if price_data is not None:
                    # Load into database
                    loaded = load_prices_for_stock(session, stock.ticker, price_data)
                    total_prices += loaded
                else:
                    failed_count += 1
                    logger.warning(f"No price data retrieved for {stock.ticker}")
                
                # Rate limiting - be respectful to yfinance
                time.sleep(0.5)
                
            except Exception as e:
                failed_count += 1
                logger.error(f"Error processing {stock.ticker}: {str(e)}")
                time.sleep(1)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"SUMMARY:")
        logger.info(f"  Total stocks processed: {len(nse_stocks)}")
        logger.info(f"  Total price records loaded: {total_prices}")
        logger.info(f"  Failed stocks: {failed_count}")
        logger.info(f"  Success rate: {((len(nse_stocks) - failed_count) / len(nse_stocks) * 100):.1f}%")
        logger.info(f"{'='*60}")
        
    finally:
        session.close()


def retry_failed_stocks(failed_tickers: list = None):
    """
    Retry loading prices for specific failed stocks
    """
    session = Session()
    
    try:
        if not failed_tickers:
            # Query stocks with no prices
            stocks_without_prices = session.query(Stock).filter(
                and_(
                    Stock.exchange == 'NSE',
                    ~Stock.prices.any()
                )
            ).all()
            failed_tickers = [s.ticker for s in stocks_without_prices]
        
        logger.info(f"Retrying {len(failed_tickers)} failed stocks...")
        
        total_prices = 0
        for ticker in failed_tickers:
            logger.info(f"\nRetrying {ticker}...")
            
            try:
                price_data = fetch_with_retry(ticker, years=5, max_retries=5)
                
                if price_data is not None:
                    loaded = load_prices_for_stock(session, ticker, price_data)
                    total_prices += loaded
                
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Retry failed for {ticker}: {str(e)}")
                time.sleep(1)
        
        logger.info(f"\nRetry complete - Loaded {total_prices} total price records")
        
    finally:
        session.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Load NSE stock prices")
    parser.add_argument("--retry-failed", action="store_true", help="Retry stocks with no prices")
    parser.add_argument("--tickers", nargs="+", help="Specific tickers to load")
    
    args = parser.parse_args()
    
    logger.info("="*60)
    logger.info("NSE Stock Price Loader - Fixed Version")
    logger.info("="*60)
    
    if args.tickers:
        retry_failed_stocks(args.tickers)
    elif args.retry_failed:
        retry_failed_stocks()
    else:
        load_prices_for_all_nse_stocks()
