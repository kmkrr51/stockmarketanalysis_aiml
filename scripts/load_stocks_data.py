#!/usr/bin/env python3
"""
Load stocks and 5-year historical data into PostgreSQL database
Supports NSE, BSE, NYSE, and NASDAQ stocks
"""

import os
import sys
from datetime import datetime, timedelta
from typing import List, Tuple
import logging

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, Session
import yfinance as yf
import pandas as pd

# Import models
from backend.database.models import Base, Stock, StockPrice

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
DB_HOST = os.getenv("DATABASE_HOST", "localhost")
DB_PORT = os.getenv("DATABASE_PORT", 5432)
DB_USER = os.getenv("DATABASE_USER", "postgres")
DB_PASSWORD = os.getenv("DATABASE_PASSWORD", "postgres123")
DB_NAME = os.getenv("DATABASE_NAME", "stockmarket_db")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Stock definitions by exchange
NSE_STOCKS = [
    ("INFY", "Infosys Limited", "IT Services", "India"),
    ("TCS", "Tata Consulting Services", "IT Services", "India"),
    ("WIPRO", "Wipro Limited", "IT Services", "India"),
    ("HCLTECH", "HCL Technologies", "IT Services", "India"),
    ("TECHM", "Tech Mahindra", "IT Services", "India"),
    ("MPHASIS", "Mphasis Limited", "IT Services", "India"),
    ("SBIN", "State Bank of India", "Banking", "India"),
    ("ICICIBANK", "ICICI Bank", "Banking", "India"),
    ("HDFC", "HDFC Bank", "Banking", "India"),
    ("AXISBANK", "Axis Bank", "Banking", "India"),
    ("KOTAKBANK", "Kotak Mahindra Bank", "Banking", "India"),
    ("RELIANCE", "Reliance Industries", "Energy", "India"),
    ("NTPC", "NTPC Limited", "Power", "India"),
    ("POWERGRID", "Power Grid Corporation", "Infrastructure", "India"),
    ("ITC", "ITC Limited", "FMCG", "India"),
    ("NESTLEIND", "Nestle India", "FMCG", "India"),
    ("BRITANNIA", "Britannia Industries", "FMCG", "India"),
    ("SUNPHARMA", "Sun Pharmaceutical", "Pharma", "India"),
    ("DRREDDY", "Dr. Reddy's Laboratories", "Pharma", "India"),
    ("CIPLA", "Cipla Limited", "Pharma", "India"),
    ("MARUTI", "Maruti Suzuki", "Auto", "India"),
    ("HINDALCO", "Hindalco Industries", "Metals", "India"),
    ("TATASTEEL", "Tata Steel", "Metals", "India"),
    ("JSWSTEEL", "JSW Steel", "Metals", "India"),
]

NYSE_STOCKS = [
    ("AAPL", "Apple Inc.", "Technology", "USA"),
    ("MSFT", "Microsoft Corporation", "Technology", "USA"),
    ("GOOGL", "Alphabet Inc.", "Technology", "USA"),
    ("AMZN", "Amazon.com Inc.", "Consumer", "USA"),
    ("TSLA", "Tesla Inc.", "Auto", "USA"),
    ("META", "Meta Platforms", "Technology", "USA"),
    ("NVDA", "NVIDIA Corporation", "Technology", "USA"),
    ("JPM", "JPMorgan Chase", "Banking", "USA"),
    ("V", "Visa Inc.", "Finance", "USA"),
    ("JNJ", "Johnson & Johnson", "Healthcare", "USA"),
]

NASDAQ_STOCKS = [
    ("TSLA", "Tesla Inc.", "Auto", "USA"),
    ("NFLX", "Netflix Inc.", "Media", "USA"),
    ("INTC", "Intel Corporation", "Technology", "USA"),
    ("AMD", "Advanced Micro Devices", "Technology", "USA"),
    ("AMZN", "Amazon.com Inc.", "Consumer", "USA"),
    ("ASML", "ASML Holding N.V.", "Technology", "USA"),
]


def init_database(engine):
    """Initialize database and create tables"""
    logger.info("Initializing database...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized")


def add_stock(db: Session, ticker: str, exchange: str, name: str, sector: str, country: str) -> Stock:
    """Add or update a stock in the database"""
    stock = db.query(Stock).filter(
        Stock.ticker == ticker.upper(),
        Stock.exchange == exchange.upper()
    ).first()
    
    if stock:
        logger.info(f"Stock {ticker} ({exchange}) already exists, skipping")
        return stock
    
    # Set currency based on exchange
    currency = "INR" if exchange.upper() in ["NSE", "BSE"] else "USD"
    
    stock = Stock(
        ticker=ticker.upper(),
        exchange=exchange.upper(),
        name=name,
        sector=sector,
        country=country,
        currency=currency,
        is_active=True
    )
    db.add(stock)
    db.commit()
    logger.info(f"✅ Added stock: {ticker} ({exchange}) - {name}")
    return stock


def fetch_stock_data(ticker: str, exchange: str, years: int = 5) -> pd.DataFrame:
    """Fetch historical data for a stock"""
    try:
        # Format ticker for yfinance
        if exchange.upper() == "NSE":
            yf_ticker = f"{ticker}.NS"
        elif exchange.upper() == "BSE":
            yf_ticker = f"{ticker}.BO"
        else:
            yf_ticker = ticker
        
        logger.info(f"Fetching {years}-year data for {ticker} ({exchange})...")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=years*365)
        
        # Fetch data
        data = yf.download(
            yf_ticker,
            start=start_date.strftime("%Y-%m-%d"),
            end=end_date.strftime("%Y-%m-%d"),
            progress=False,
            timeout=30
        )
        
        if data.empty:
            logger.warning(f"No data found for {ticker} ({exchange})")
            return pd.DataFrame()
        
        # Reset index to make Date a column
        data.reset_index(inplace=True)
        
        logger.info(f"✅ Fetched {len(data)} rows for {ticker} ({exchange})")
        return data
    
    except Exception as e:
        logger.error(f"❌ Error fetching data for {ticker} ({exchange}): {str(e)}")
        return pd.DataFrame()


def load_stock_prices(db: Session, stock: Stock, data: pd.DataFrame) -> int:
    """Load stock price data into database"""
    if data.empty:
        return 0
    
    try:
        count = 0
        for idx, row in data.iterrows():
            # Check if price already exists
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
        
        db.commit()
        logger.info(f"✅ Loaded {count} price records for {stock.ticker}")
        return count
    
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error loading prices for {stock.ticker}: {str(e)}")
        return 0


def main():
    """Main function to load stocks and data"""
    logger.info("=" * 60)
    logger.info("Starting Stock Data Loading")
    logger.info("=" * 60)
    logger.info(f"Database: {DB_HOST}:{DB_PORT}/{DB_NAME}")
    
    try:
        # Create database engine
        engine = create_engine(DATABASE_URL, echo=False)
        Session = sessionmaker(bind=engine)
        db = Session()
        
        # Initialize database
        init_database(engine)
        
        # Combined stock list
        all_stocks = [
            (ticker, name, sector, country, "NSE") for ticker, name, sector, country in NSE_STOCKS
        ] + [
            (ticker, name, sector, country, "NYSE") for ticker, name, sector, country in NYSE_STOCKS
        ]
        
        total_added = 0
        total_prices = 0
        
        logger.info(f"\nLoading {len(all_stocks)} stocks...")
        
        for ticker, name, sector, country, exchange in all_stocks:
            try:
                # Add stock to database
                stock = add_stock(db, ticker, exchange, name, sector, country)
                
                # Fetch historical data
                data = fetch_stock_data(ticker, exchange, years=5)
                
                if not data.empty:
                    # Load prices
                    prices_count = load_stock_prices(db, stock, data)
                    total_prices += prices_count
                
                total_added += 1
                
            except Exception as e:
                logger.error(f"❌ Error processing {ticker}: {str(e)}")
                continue
        
        db.close()
        
        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("Loading Complete!")
        logger.info("=" * 60)
        logger.info(f"Total Stocks Added: {total_added}")
        logger.info(f"Total Price Records: {total_prices}")
        
        # Get statistics
        db = Session()
        stock_count = db.query(func.count(Stock.id)).scalar()
        price_count = db.query(func.count(StockPrice.id)).scalar()
        logger.info(f"\nDatabase Statistics:")
        logger.info(f"  Total Stocks: {stock_count}")
        logger.info(f"  Total Price Records: {price_count}")
        
        # Stock count by exchange
        nse_count = db.query(func.count(Stock.id)).filter(Stock.exchange == "NSE").scalar()
        nyse_count = db.query(func.count(Stock.id)).filter(Stock.exchange == "NYSE").scalar()
        logger.info(f"  NSE Stocks: {nse_count}")
        logger.info(f"  NYSE Stocks: {nyse_count}")
        
        db.close()
        
        logger.info("\n✅ All stocks and data loaded successfully!")
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
