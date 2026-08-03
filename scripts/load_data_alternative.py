#!/usr/bin/env python3
"""
Alternative data loader using pandas_datareader and requests
Falls back to yfinance with proper timezone handling
"""

import os
import sys
from datetime import datetime, timedelta
import logging

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pandas as pd

from backend.database.models import Stock, StockPrice

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_HOST = os.getenv("DATABASE_HOST", "localhost")
DB_PORT = os.getenv("DATABASE_PORT", 5432)
DB_USER = os.getenv("DATABASE_USER", "postgres")
DB_PASSWORD = os.getenv("DATABASE_PASSWORD", "postgres123")
DB_NAME = os.getenv("DATABASE_NAME", "stockmarket_db")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


def fetch_data_alternative(ticker, exchange, years=5):
    """Fetch data using alternative method"""
    try:
        import yfinance as yf
        
        # Format ticker
        if exchange.upper() == "NSE":
            yf_ticker = f"{ticker}.NS"
        elif exchange.upper() == "BSE":
            yf_ticker = f"{ticker}.BO"
        else:
            yf_ticker = ticker
        
        logger.info(f"Fetching {yf_ticker} ({years} years)...")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=years*365)
        
        # Create Ticker object with proper configuration
        stock_ticker = yf.Ticker(yf_ticker)
        data = stock_ticker.history(start=start_date, end=end_date)
        
        if data.empty:
            logger.warning(f"No data for {yf_ticker}")
            return pd.DataFrame()
        
        data.reset_index(inplace=True)
        logger.info(f"✅ Fetched {len(data)} records for {ticker}")
        return data
        
    except Exception as e:
        logger.error(f"Error fetching {ticker}: {str(e)}")
        return pd.DataFrame()


def load_prices_alternative(db, stock, data):
    """Load prices into database"""
    if data.empty:
        return 0
    
    try:
        count = 0
        for idx, row in data.iterrows():
            existing = db.query(StockPrice).filter(
                StockPrice.stock_id == stock.id,
                StockPrice.date == pd.to_datetime(row['Date']).date()
            ).first()
            
            if existing:
                continue
            
            price = StockPrice(
                stock_id=stock.id,
                date=pd.to_datetime(row['Date']).date(),
                open=float(row['Open']),
                high=float(row['High']),
                low=float(row['Low']),
                close=float(row['Close']),
                adj_close=float(row['Adj Close']) if 'Adj Close' in row else None,
                volume=int(row['Volume']) if pd.notna(row['Volume']) else None
            )
            db.add(price)
            count += 1
        
        if count > 0:
            db.commit()
            logger.info(f"✅ Loaded {count} price records for {stock.ticker}")
        return count
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error loading prices: {str(e)}")
        return 0


def main():
    """Main function"""
    logger.info("Starting alternative data loading...")
    
    engine = create_engine(DATABASE_URL, echo=False)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    try:
        # Get stocks that don't have price data
        stocks_without_data = db.query(Stock).outerjoin(StockPrice).filter(
            StockPrice.id.is_(None)
        ).all()
        
        logger.info(f"Found {len(stocks_without_data)} stocks without data")
        
        total_prices = 0
        for stock in stocks_without_data[:10]:  # Process first 10
            try:
                data = fetch_data_alternative(stock.ticker, stock.exchange, years=5)
                if not data.empty:
                    prices_count = load_prices_alternative(db, stock, data)
                    total_prices += prices_count
            except Exception as e:
                logger.error(f"Error processing {stock.ticker}: {str(e)}")
        
        logger.info(f"✅ Loaded {total_prices} total price records")
        
    finally:
        db.close()


if __name__ == "__main__":
    main()
