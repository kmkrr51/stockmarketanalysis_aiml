#!/usr/bin/env python3
"""
Load NSE stock prices from official NSE Bhavcopy CSV files
- Official NSE archive data
- FREE access with proper headers
- Daily OHLC + volume data
"""

import os
import sys
import time
import logging
from datetime import datetime, timedelta
from typing import Optional
import requests
import pandas as pd
import io

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from sqlalchemy import create_engine, and_
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.database.models import Stock, StockPrice

# NSE Bhavcopy Configuration
NSE_BHAVCOPY_URL_TEMPLATE = "https://archives.nseindia.com/content/historical/EQUITIES/{date}/bhavcopy_{date_compact}.csv"
NSE_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}


def fetch_bhavcopy_for_date(date: datetime) -> Optional[pd.DataFrame]:
    """
    Fetch NSE Bhavcopy CSV for a specific date
    
    Bhavcopy format: Historical daily data from NSE
    Columns: SYMBOL, SERIES, OPEN, HIGH, LOW, CLOSE, LAST, PREVCLOSE, TOTTRDQTY, TOTTRDVAL
    """
    try:
        # Format: DDMMMYY (e.g., 03AUG26)
        date_compact = date.strftime('%d%b%y').upper()
        date_full = date.strftime('%d%b%Y').upper()
        
        url = f"https://archives.nseindia.com/content/historical/EQUITIES/{date_full}/bhavcopy_{date_compact}.csv"
        
        logger.debug(f"Fetching Bhavcopy for {date.date()}...")
        
        response = requests.get(url, headers=NSE_HEADERS, timeout=10)
        
        if response.status_code == 404:
            logger.debug(f"No data for {date.date()} (weekend/holiday)")
            return None
        
        if response.status_code != 200:
            logger.warning(f"HTTP {response.status_code} for {date.date()}")
            return None
        
        # Parse CSV
        df = pd.read_csv(io.StringIO(response.text))
        
        if df.empty:
            return None
        
        # Standardize columns
        df.columns = df.columns.str.strip().str.upper()
        
        # Keep only NSE Equities
        if 'SERIES' in df.columns:
            df = df[df['SERIES'] == 'EQ']
        
        logger.debug(f"Fetched {len(df)} stocks for {date.date()}")
        return df
        
    except requests.Timeout:
        logger.warning(f"Timeout fetching {date.date()}")
        return None
    except Exception as e:
        logger.warning(f"Error fetching {date.date()}: {str(e)[:50]}")
        return None


def load_nse_stock_prices_from_bhavcopy():
    """
    Load NSE stock prices by fetching daily Bhavcopy files
    Strategy: Download last 5 years of daily Bhavcopy CSVs
    
    Note: This is SLOW (250 trading days × 5 years = 1250 API calls)
    But it's FREE and OFFICIAL from NSE
    """
    session = Session()
    
    try:
        # Get stocks without prices
        stocks_without_prices = session.query(Stock).filter(
            and_(
                Stock.exchange == 'NSE',
                ~Stock.id.in_(
                    session.query(StockPrice.stock_id).distinct()
                )
            )
        ).all()
        
        # Create a map of ticker -> stock_id for quick lookup
        ticker_to_id = {stock.ticker: stock.id for stock in stocks_without_prices}
        
        logger.info(f"Found {len(stocks_without_prices)} NSE stocks without prices")
        logger.info(f"Will fetch daily Bhavcopy from NSE archives")
        logger.info(f"Estimated time: ~30-60 minutes (250 trading days × 5 years)")
        logger.info("")
        
        total_prices = 0
        successful_dates = 0
        failed_dates = 0
        
        # Generate list of last 5 years of dates (skip weekends)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365*5)
        
        current_date = start_date
        dates_to_fetch = []
        
        while current_date <= end_date:
            # Skip weekends
            if current_date.weekday() < 5:  # Monday=0, Sunday=6
                dates_to_fetch.append(current_date)
            current_date += timedelta(days=1)
        
        logger.info(f"Will fetch {len(dates_to_fetch)} trading days of data")
        logger.info("")
        
        for idx, date in enumerate(dates_to_fetch, 1):
            try:
                # Fetch Bhavcopy for this date
                bhavcopy_df = fetch_bhavcopy_for_date(date)
                
                if bhavcopy_df is None or bhavcopy_df.empty:
                    failed_dates += 1
                    continue
                
                successful_dates += 1
                
                # Process each stock in this day's data
                for _, row in bhavcopy_df.iterrows():
                    ticker = row.get('SYMBOL', '').strip()
                    
                    if ticker not in ticker_to_id:
                        continue  # Stock not in our database
                    
                    stock_id = ticker_to_id[ticker]
                    
                    # Check if price record already exists
                    existing = session.query(StockPrice).filter(
                        and_(
                            StockPrice.stock_id == stock_id,
                            StockPrice.date == date.date()
                        )
                    ).first()
                    
                    if existing:
                        continue
                    
                    # Create price record
                    try:
                        price_record = StockPrice(
                            stock_id=stock_id,
                            date=date.date(),
                            open=float(row.get('OPEN', 0)),
                            high=float(row.get('HIGH', 0)),
                            low=float(row.get('LOW', 0)),
                            close=float(row.get('CLOSE', 0)),
                            adj_close=float(row.get('CLOSE', 0)),  # Use CLOSE as adj_close
                            volume=int(row.get('TOTTRDQTY', 0))
                        )
                        
                        session.add(price_record)
                        total_prices += 1
                        
                    except Exception as e:
                        logger.debug(f"Error processing {ticker}: {str(e)[:50]}")
                        continue
                
                # Commit every 100 dates
                if idx % 100 == 0:
                    session.commit()
                    logger.info(f"[{idx:3d}/{len(dates_to_fetch)}] Loaded {total_prices} prices from {successful_dates} dates")
                
                # Rate limiting (NSE servers are slow)
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error processing {date.date()}: {str(e)[:80]}")
                failed_dates += 1
                continue
        
        # Final commit
        session.commit()
        
        logger.info("")
        logger.info("="*70)
        logger.info("NSE BHAVCOPY DATA LOADING SUMMARY")
        logger.info("="*70)
        logger.info(f"  Total prices loaded: {total_prices}")
        logger.info(f"  Successful dates: {successful_dates}")
        logger.info(f"  Failed/skipped dates: {failed_dates}")
        logger.info(f"  Data source: NSE Official Bhavcopy Archives")
        logger.info("="*70)
        
        return total_prices
        
    finally:
        session.close()


if __name__ == "__main__":
    logger.info("="*70)
    logger.info("NSE PRICE LOADER - OFFICIAL BHAVCOPY DATA")
    logger.info("="*70)
    logger.info("Source: NSE Bhavcopy Archives (Official Government Data)")
    logger.info("="*70)
    
    load_nse_stock_prices_from_bhavcopy()
