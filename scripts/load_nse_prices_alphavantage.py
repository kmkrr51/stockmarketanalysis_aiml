#!/usr/bin/env python3
"""
Load 5-year NSE stock prices using Alpha Vantage API (FREE)
API Key: XU7BIF6M2RXAKDC5
Rate: 5 calls/minute, 500 calls/day (FREE tier)
"""

import os
import sys
import time
import logging
from datetime import datetime, timedelta
from typing import Optional
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from sqlalchemy import create_engine, and_, func
from sqlalchemy.orm import sessionmaker
import pandas as pd
import requests

DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.database.models import Stock, StockPrice

# Alpha Vantage Configuration
ALPHA_VANTAGE_API_KEY = "XU7BIF6M2RXAKDC5"
ALPHA_VANTAGE_BASE_URL = "https://www.alphavantage.co/query"
RATE_LIMIT_DELAY = 12.5  # 5 calls per minute = 1 call per 12 seconds
REQUEST_TIMEOUT = 30


def fetch_with_alpha_vantage(ticker: str, years: int = 5) -> Optional[pd.DataFrame]:
    """
    Fetch NSE stock data from Alpha Vantage API (FREE tier)
    
    Alpha Vantage FREE tier parameters:
    - function: TIME_SERIES_DAILY (free endpoint, includes open/high/low/close/volume)
    - symbol: Ticker name (Alpha Vantage accepts Indian stock symbols directly)
    - outputsize: full (all available data for 5+ years)
    - datatype: json
    
    NOTE: TIME_SERIES_DAILY_ADJUSTED is PREMIUM only. Use TIME_SERIES_DAILY for free tier.
    """
    try:
        logger.info(f"Fetching {ticker} from Alpha Vantage (FREE tier)...")
        
        params = {
            'function': 'TIME_SERIES_DAILY',  # FREE tier endpoint
            'symbol': ticker,
            'outputsize': 'full',  # Get all historical data
            'apikey': ALPHA_VANTAGE_API_KEY,
            'datatype': 'json'
        }
        
        response = requests.get(
            ALPHA_VANTAGE_BASE_URL,
            params=params,
            timeout=REQUEST_TIMEOUT
        )
        
        if response.status_code != 200:
            logger.warning(f"HTTP {response.status_code} for {ticker}")
            return None
        
        data = response.json()
        
        # Check for errors
        if 'Error Message' in data:
            logger.warning(f"API Error for {ticker}: {data['Error Message']}")
            return None
        
        if 'Note' in data:  # Rate limit message
            logger.warning(f"Rate limit hit: {data['Note']}")
            return None
        
        if 'Information' in data:
            logger.debug(f"Information: {data['Information']}")
            # This could be premium endpoint message, try to continue
            # since we're using the free endpoint
        
        # Extract time series data
        if 'Time Series (Daily)' not in data:
            logger.warning(f"No time series data for {ticker}")
            logger.debug(f"Response keys: {list(data.keys())}")
            return None
        
        time_series = data['Time Series (Daily)']
        
        if not time_series:
            logger.warning(f"Empty time series for {ticker}")
            return None
        
        # Convert to DataFrame
        df = pd.DataFrame.from_dict(time_series, orient='index')
        df.index = pd.to_datetime(df.index)
        df.index.name = 'date'
        
        # Standardize column names (Alpha Vantage uses numbers with spaces)
        # e.g., "1. open", "2. high", "3. low", "4. close", "5. volume"
        df = df.astype(float)
        
        # Rename columns to match our schema
        # For TIME_SERIES_DAILY, we don't have adjusted close, so use close as adj_close
        df_clean = pd.DataFrame({
            'open': df['1. open'].values,
            'high': df['2. high'].values,
            'low': df['3. low'].values,
            'close': df['4. close'].values,
            'adj_close': df['4. close'].values,  # Use close as adj_close for free tier
            'volume': df['5. volume'].values
        }, index=df.index)
        
        # Sort by date ascending
        df_clean = df_clean.sort_index()
        
        # Filter to last N years
        cutoff_date = datetime.now() - timedelta(days=365 * years)
        df_clean = df_clean[df_clean.index >= cutoff_date]
        
        logger.info(f"✓ Fetched {len(df_clean)} records for {ticker}")
        return df_clean
        
    except requests.Timeout:
        logger.error(f"Timeout fetching {ticker}")
        return None
    except Exception as e:
        logger.error(f"Error fetching {ticker}: {str(e)[:100]}")
        return None


def load_prices_for_stock(session, stock_id: int, ticker: str, price_data: pd.DataFrame) -> int:
    """Load price data into database"""
    try:
        if price_data is None or price_data.empty:
            return 0
        
        loaded_count = 0
        for price_date, row in price_data.iterrows():
            try:
                price_date_obj = pd.to_datetime(price_date).date()
                
                # Check if exists
                existing = session.query(StockPrice).filter(
                    and_(
                        StockPrice.stock_id == stock_id,
                        StockPrice.date == price_date_obj
                    )
                ).first()
                
                if existing:
                    continue
                
                # Create record
                price_record = StockPrice(
                    stock_id=stock_id,
                    date=price_date_obj,
                    open=float(row.get('open', 0)),
                    high=float(row.get('high', 0)),
                    low=float(row.get('low', 0)),
                    close=float(row.get('close', 0)),
                    adj_close=float(row.get('adj_close', 0)),
                    volume=int(row.get('volume', 0))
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


def load_real_prices_alpha_vantage():
    """Load real NSE prices using Alpha Vantage"""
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
        logger.info(f"Rate limit: 5 calls/minute = ~1 call per {RATE_LIMIT_DELAY}s")
        logger.info(f"Estimated time: {len(stocks_without_prices) * RATE_LIMIT_DELAY / 60:.1f} minutes")
        logger.info("")
        
        total_prices = 0
        successful = 0
        failed_stocks = []
        api_calls = 0
        start_time = time.time()
        
        for idx, stock in enumerate(stocks_without_prices, 1):
            try:
                # Respect rate limiting
                if api_calls > 0:
                    elapsed = time.time() - start_time
                    expected_elapsed = api_calls * RATE_LIMIT_DELAY
                    if elapsed < expected_elapsed:
                        sleep_time = expected_elapsed - elapsed
                        logger.debug(f"Rate limiting: sleeping {sleep_time:.1f}s...")
                        time.sleep(sleep_time)
                
                logger.info(f"[{idx:3d}/{len(stocks_without_prices)}] {stock.ticker:12s} - Fetching...")
                
                price_data = fetch_with_alpha_vantage(stock.ticker, years=5)
                api_calls += 1
                
                if price_data is not None and not price_data.empty:
                    loaded = load_prices_for_stock(session, stock.id, stock.ticker, price_data)
                    if loaded > 0:
                        total_prices += loaded
                        successful += 1
                        logger.info(f"  → ✓ Loaded {loaded} records")
                    else:
                        failed_stocks.append(stock.ticker)
                        logger.info(f"  → ✗ No records loaded")
                else:
                    failed_stocks.append(stock.ticker)
                    logger.info(f"  → ✗ No data received")
                
            except Exception as e:
                failed_stocks.append(stock.ticker)
                logger.error(f"✗ Error: {str(e)[:50]}")
        
        logger.info("")
        logger.info("="*70)
        logger.info("ALPHA VANTAGE DATA LOADING SUMMARY")
        logger.info("="*70)
        logger.info(f"  Stocks processed: {len(stocks_without_prices)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {len(failed_stocks)}")
        logger.info(f"  Total prices loaded: {total_prices}")
        logger.info(f"  Success rate: {(successful/len(stocks_without_prices)*100):.1f}%")
        logger.info(f"  API calls made: {api_calls}")
        logger.info(f"  Total time: {(time.time() - start_time)/60:.1f} minutes")
        
        if failed_stocks:
            logger.info(f"\n  Failed stocks: {', '.join(failed_stocks[:20])}")
            if len(failed_stocks) > 20:
                logger.info(f"  ... and {len(failed_stocks) - 20} more")
        
        logger.info("="*70)
        
        return total_prices
        
    finally:
        session.close()


if __name__ == "__main__":
    logger.info("="*70)
    logger.info("NSE PRICE LOADER - ALPHA VANTAGE FREE API")
    logger.info("="*70)
    logger.info(f"API Key: {ALPHA_VANTAGE_API_KEY}")
    logger.info(f"Rate Limit: 5 calls/minute (FREE tier)")
    logger.info("="*70)
    
    load_real_prices_alpha_vantage()
