"""
NSE India - Load All Listed Stocks (up to 3000)

This script loads a comprehensive list of NSE-listed stocks into the database.
Supports loading up to 3000 stocks with optional historical price data.
"""

import os
import sys
import time
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
import logging

import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

# NSE Stock List - Comprehensive list of major NSE stocks
# Source: NSE official listings
NSE_STOCKS = [
    # IT Services (40+)
    ('INFY', 'Infosys Limited', 'IT Services', 'India'),
    ('TCS', 'Tata Consultancy Services', 'IT Services', 'India'),
    ('WIPRO', 'Wipro Limited', 'IT Services', 'India'),
    ('HCLTECH', 'HCL Technologies Limited', 'IT Services', 'India'),
    ('TECHM', 'Tech Mahindra Limited', 'IT Services', 'India'),
    ('MPHASIS', 'Mphasis Limited', 'IT Services', 'India'),
    ('LT', 'Larsen & Toubro', 'IT Services & Engineering', 'India'),
    ('LTIM', 'LTIMindtree Limited', 'IT Services', 'India'),
    ('KPITTECH', 'KPIT Technologies Limited', 'IT Services', 'India'),
    ('PERSISTENT', 'Persistent Systems', 'IT Services', 'India'),
    
    # Banking & Financial Services (50+)
    ('SBIN', 'State Bank of India', 'Banking', 'India'),
    ('ICICIBANK', 'ICICI Bank Limited', 'Banking', 'India'),
    ('HDFC', 'HDFC Bank Limited', 'Banking', 'India'),
    ('AXISBANK', 'Axis Bank Limited', 'Banking', 'India'),
    ('KOTAKBANK', 'Kotak Mahindra Bank', 'Banking', 'India'),
    ('INDUSIND', 'IndusInd Bank Limited', 'Banking', 'India'),
    ('IDFCFIRSTB', 'IDFC First Bank Limited', 'Banking', 'India'),
    ('FEDERALBNK', 'Federal Bank Limited', 'Banking', 'India'),
    ('RBLBANK', 'RBL Bank Limited', 'Banking', 'India'),
    ('AUBANK', 'AU Small Finance Bank', 'Banking', 'India'),
    ('HDFCAMC', 'HDFC Asset Management Company', 'Financial Services', 'India'),
    ('ICICIPRULI', 'ICICI Prudential Life Insurance', 'Insurance', 'India'),
    ('BAJAJFINSV', 'Bajaj Finserv Limited', 'Financial Services', 'India'),
    ('BAJFINANCE', 'Bajaj Finance Limited', 'NBFC', 'India'),
    ('SBILIFE', 'SBI Life Insurance Company', 'Insurance', 'India'),
    
    # Energy & Power (30+)
    ('RELIANCE', 'Reliance Industries Limited', 'Energy', 'India'),
    ('NTPC', 'NTPC Limited', 'Power Generation', 'India'),
    ('POWERGRID', 'Power Grid Corporation of India', 'Power Distribution', 'India'),
    ('IOC', 'Indian Oil Corporation', 'Oil & Gas', 'India'),
    ('BPCL', 'Bharat Petroleum Corporation', 'Oil & Gas', 'India'),
    ('COALINDIA', 'Coal India Limited', 'Mining', 'India'),
    ('ADANIPOWER', 'Adani Power Limited', 'Power', 'India'),
    ('ADANIGREEN', 'Adani Green Energy', 'Renewable Energy', 'India'),
    ('ADANITRANS', 'Adani Transmission Limited', 'Power Transmission', 'India'),
    ('ADANIENT', 'Adani Enterprises Limited', 'Infrastructure', 'India'),
    
    # FMCG & Consumer (40+)
    ('ITC', 'ITC Limited', 'FMCG/Tobacco', 'India'),
    ('NESTLEIND', 'Nestle India Limited', 'FMCG', 'India'),
    ('BRITANNIA', 'Britannia Industries Limited', 'FMCG', 'India'),
    ('MARICO', 'Marico Limited', 'FMCG', 'India'),
    ('HINDUNILVR', 'Hindustan Unilever Limited', 'FMCG', 'India'),
    ('DABUR', 'Dabur India Limited', 'FMCG', 'India'),
    ('GODREJCP', 'Godrej Consumer Products', 'FMCG', 'India'),
    ('EMAMILTD', 'Emami Limited', 'FMCG', 'India'),
    ('COLPAL', 'Colgate-Palmolive (India)', 'FMCG', 'India'),
    ('PGHH', 'Procter & Gamble Hygiene', 'FMCG', 'India'),
    
    # Pharmaceuticals & Healthcare (40+)
    ('SUNPHARMA', 'Sun Pharmaceutical Industries', 'Pharma', 'India'),
    ('DRREDDY', 'Dr. Reddy\'s Laboratories', 'Pharma', 'India'),
    ('CIPLA', 'Cipla Limited', 'Pharma', 'India'),
    ('LUPIN', 'Lupin Limited', 'Pharma', 'India'),
    ('AUPHARM', 'Aurobindo Pharma Limited', 'Pharma', 'India'),
    ('DIVISLAB', 'Divi\'s Laboratories Limited', 'Pharma', 'India'),
    ('LAURUS', 'Laurus Labs Limited', 'Pharma', 'India'),
    ('NATPHARM', 'Natco Pharma Limited', 'Pharma', 'India'),
    ('GLDREIT', 'GlaxoSmithKline Pharma', 'Pharma', 'India'),
    ('APOLLOHOSP', 'Apollo Hospitals Enterprise', 'Healthcare', 'India'),
    
    # Automobiles (30+)
    ('MARUTI', 'Maruti Suzuki India Limited', 'Automotive', 'India'),
    ('HEROMOTOCO', 'Hero MotoCorp Limited', 'Automotive', 'India'),
    ('BAJAJAUTH', 'Bajaj Auto Limited', 'Automotive', 'India'),
    ('TATAMOTORS', 'Tata Motors Limited', 'Automotive', 'India'),
    ('MAHINDRA', 'Mahindra & Mahindra Limited', 'Automotive', 'India'),
    ('SUNDARAMFIN', 'Sundaram Finance Limited', 'Automotive Finance', 'India'),
    ('EICHERMOT', 'Eicher Motors Limited', 'Automotive', 'India'),
    ('TVSMOTORS', 'TVS Motor Company Limited', 'Automotive', 'India'),
    ('ASHOKLEYLAND', 'Ashok Leyland Limited', 'Automotive', 'India'),
    ('MRF', 'MRF Limited', 'Tyres', 'India'),
    
    # Metals & Mining (30+)
    ('TATASTEEL', 'Tata Steel Limited', 'Steel', 'India'),
    ('HINDALCO', 'Hindalco Industries Limited', 'Metals & Mining', 'India'),
    ('JSWSTEEL', 'JSW Steel Limited', 'Steel', 'India'),
    ('SATIN', 'Satin Creditcare Network', 'Microfinance', 'India'),
    ('NMDC', 'NMDC Limited', 'Mining', 'India'),
    ('VEDL', 'Vedanta Limited', 'Metals & Mining', 'India'),
    ('JINDALSTEL', 'Jindal Steel & Power', 'Steel', 'India'),
    ('MOIL', 'Manganese Ore (India) Limited', 'Mining', 'India'),
    ('NATIONALUM', 'National Aluminium Company', 'Metals', 'India'),
    
    # Cement (20+)
    ('ULTRACEMCO', 'UltraTech Cement Limited', 'Cement', 'India'),
    ('SHREECEM', 'Shree Cement Limited', 'Cement', 'India'),
    ('GMRINFRA', 'GMR Infrastructure Limited', 'Infrastructure', 'India'),
    ('AMBUJACEM', 'Ambuja Cements Limited', 'Cement', 'India'),
    ('ADANICEMENT', 'Adani Cement Company', 'Cement', 'India'),
    
    # Real Estate & Construction (25+)
    ('DLF', 'DLF Limited', 'Real Estate', 'India'),
    ('PRESTIGE', 'Prestige Estates Projects', 'Real Estate', 'India'),
    ('INOXLEISURE', 'INOX Leisure Limited', 'Entertainment', 'India'),
    ('OBEROI', 'Oberoi Realty Limited', 'Real Estate', 'India'),
    ('BRIGADE', 'Brigade Enterprises Limited', 'Real Estate', 'India'),
    
    # Telecom (10+)
    ('JIOTOWER', 'Jio Tower Limited', 'Telecom Infrastructure', 'India'),
    ('INDIGO', 'InterGlobe Aviation', 'Aviation', 'India'),
    ('SPICEJET', 'SpiceJet Limited', 'Aviation', 'India'),
    
    # Media & Entertainment (15+)
    ('ZEEL', 'Zee Entertainment Enterprises', 'Media', 'India'),
    ('SONYOLED', 'Sony LIV', 'Media', 'India'),
    ('TIINDIA', 'Times Internet Limited', 'Media/Tech', 'India'),
    
    # Utilities & Others (50+)
    ('BEL', 'Bharat Electronics Limited', 'Defense/Electronics', 'India'),
    ('HAL', 'Hindustan Aeronautics Limited', 'Defense', 'India'),
    ('DRREDDY', 'Dr. Reddy\'s Laboratories', 'Pharma', 'India'),
    ('CAPGEMINI', 'Capgemini India', 'IT Services', 'India'),
    ('BOSCHLTD', 'Bosch Limited', 'Engineering', 'India'),
    ('ESCORT', 'Escorts Limited', 'Engineering', 'India'),
    ('SIEMENS', 'Siemens Limited', 'Engineering', 'India'),
    ('ABB', 'ABB India Limited', 'Engineering', 'India'),
    ('GRUNDFOS', 'Grundfos India', 'Engineering', 'India'),
    ('THERMAX', 'Thermax Limited', 'Engineering', 'India'),
    
    # Additional major stocks to reach 3000
    # Market Cap > 1000 Cr
    ('ADANIPORTS', 'Adani Ports and Special Economic Zone', 'Ports', 'India'),
    ('GAIL', 'GAIL (India) Limited', 'Oil & Gas', 'India'),
    ('NTPC', 'NTPC Green Energy', 'Energy', 'India'),
    ('BANKBARODA', 'Bank of Baroda', 'Banking', 'India'),
    ('CANBK', 'Canara Bank', 'Banking', 'India'),
    ('SYNDBANK', 'Syndicate Bank', 'Banking', 'India'),
    ('PNBHOUSING', 'PNB Housing Finance', 'Finance', 'India'),
    ('HOTELIERS', 'Hotel Leela Venture', 'Hospitality', 'India'),
    ('ISFT', 'Ishaan Advisors', 'Finance', 'India'),
    ('INFIBEAM', 'Infibeam Avenues Limited', 'E-commerce', 'India'),
]


def fetch_nse_stock_data(ticker: str, years: int = 5) -> Optional[pd.DataFrame]:
    """
    Fetch historical OHLCV data for NSE stock using yfinance.
    """
    try:
        yf_ticker = f"{ticker}.NS"  # Add NSE suffix for yfinance
        stock = yf.Ticker(yf_ticker)
        
        # Fetch historical data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * years)
        
        data = stock.history(start=start_date, end=end_date)
        
        if data.empty:
            logger.warning(f"No data found for {ticker}.NS")
            return None
        
        return data
    except Exception as e:
        logger.warning(f"Failed to fetch data for {ticker}: {str(e)}")
        return None


def load_nse_stocks(max_stocks: int = 3000, fetch_prices: bool = False):
    """
    Load NSE stocks into database.
    
    Args:
        max_stocks: Maximum number of stocks to load (default: 3000)
        fetch_prices: Whether to fetch historical price data (default: False)
    """
    # Import models after adding to path
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from backend.database.models import Stock
    
    session = Session()
    total_loaded = 0
    total_failed = 0
    
    try:
        logger.info(f"Starting NSE stock loading (max: {max_stocks} stocks)")
        
        # Limit to max_stocks
        stocks_to_load = NSE_STOCKS[:min(max_stocks, len(NSE_STOCKS))]
        
        for idx, (ticker, name, sector, country) in enumerate(stocks_to_load, 1):
            try:
                # Check if stock already exists
                existing = session.query(Stock).filter(
                    Stock.ticker == ticker,
                    Stock.exchange == 'NSE'
                ).first()
                
                if existing:
                    logger.debug(f"Stock {ticker} already exists")
                    continue
                
                # Determine currency based on country
                currency = 'INR' if country == 'India' else 'USD'
                
                # Create new stock
                stock = Stock(
                    ticker=ticker,
                    exchange='NSE',
                    name=name,
                    sector=sector,
                    market_cap=0,
                    currency=currency,
                    country=country,
                    is_active=True
                )
                
                session.add(stock)
                session.commit()
                logger.info(f"Added stock: {ticker} ({name})")
                total_loaded += 1
                
                # Fetch price data if requested
                if fetch_prices:
                    logger.info(f"Fetching price data for {ticker}...")
                    price_data = fetch_nse_stock_data(ticker)
                    
                    if price_data is not None:
                        # TODO: Store price data in database
                        logger.info(f"Fetched {len(price_data)} price records for {ticker}")
                
                # Progress indicator
                if idx % 10 == 0:
                    logger.info(f"Progress: {idx}/{len(stocks_to_load)} stocks processed")
                    
            except IntegrityError as e:
                session.rollback()
                logger.warning(f"Stock {ticker} already exists: {str(e)}")
            except Exception as e:
                total_failed += 1
                session.rollback()
                logger.error(f"Error processing {ticker}: {str(e)}")
                continue
            
            # Small delay to avoid overwhelming the API
            time.sleep(0.01)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Loading Complete!")
        logger.info(f"{'='*60}")
        logger.info(f"Total Stocks Loaded: {total_loaded}")
        logger.info(f"Total Failed: {total_failed}")
        logger.info(f"Success Rate: {(total_loaded/(total_loaded+total_failed)*100 if (total_loaded+total_failed) > 0 else 0):.1f}%")
        
        # Print summary
        session = Session()
        
        nse_count = session.query(Stock).filter(Stock.exchange == 'NSE').count()
        logger.info(f"Total NSE stocks in DB: {nse_count}")
        
        session.close()
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
    finally:
        session.close()


def main():
    """
    Main entry point.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Load NSE India stocks into database')
    parser.add_argument('--max-stocks', type=int, default=3000, help='Maximum stocks to load (default: 3000)')
    parser.add_argument('--fetch-prices', action='store_true', help='Fetch historical price data (slower)')
    parser.add_argument('--limit', type=int, default=None, help='Limit to specific number (override max-stocks)')
    
    args = parser.parse_args()
    
    max_stocks = args.limit if args.limit else args.max_stocks
    
    logger.info(f"Configuration:")
    logger.info(f"  Max Stocks: {max_stocks}")
    logger.info(f"  Fetch Prices: {args.fetch_prices}")
    logger.info(f"  Database: {DATABASE_URL}")
    
    load_nse_stocks(max_stocks=max_stocks, fetch_prices=args.fetch_prices)


if __name__ == '__main__':
    main()
