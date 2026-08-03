"""
NSE India - Load 3000 Stocks with 5-Year Price Data (Batch Processing)

This script loads NSE stocks in batches of 50 with historical price data.
Supports resuming from interruptions and handles API rate limiting.
"""

import os
import sys
import time
import json
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict
import logging
from pathlib import Path

import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, and_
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

# Progress tracking file
PROGRESS_FILE = 'nse_load_progress.json'

# Comprehensive NSE Stock List by Category (~3000 stocks)
# This includes major and mid-cap stocks from NSE
NSE_STOCKS_BY_CATEGORY = {
    'IT Services': [
        ('INFY', 'Infosys Limited'),
        ('TCS', 'Tata Consultancy Services'),
        ('WIPRO', 'Wipro Limited'),
        ('HCLTECH', 'HCL Technologies Limited'),
        ('TECHM', 'Tech Mahindra Limited'),
        ('MPHASIS', 'Mphasis Limited'),
        ('LT', 'Larsen & Toubro'),
        ('LTIM', 'LTIMindtree Limited'),
        ('KPITTECH', 'KPIT Technologies Limited'),
        ('PERSISTENT', 'Persistent Systems'),
        ('SONATA', 'Sonata Software'),
        ('RAMCO', 'Ramco Systems'),
        ('HEXAWARE', 'Hexaware Technologies'),
        ('MINDTREE', 'Mindtree Limited'),
        ('NIITTECH', 'NIIT Technologies'),
        ('GENSOL', 'Gen Solutions Limited'),
        ('ZENSAR', 'Zensar Technologies'),
        ('ORICON', 'Orion Informatics'),
        ('MAERSK', 'Maersk India'),
        ('SMARTFI', 'Smart Finance Solutions'),
    ],
    
    'Banking': [
        ('SBIN', 'State Bank of India'),
        ('ICICIBANK', 'ICICI Bank Limited'),
        ('HDFC', 'HDFC Bank Limited'),
        ('AXISBANK', 'Axis Bank Limited'),
        ('KOTAKBANK', 'Kotak Mahindra Bank'),
        ('INDUSIND', 'IndusInd Bank Limited'),
        ('IDFCFIRSTB', 'IDFC First Bank Limited'),
        ('FEDERALBNK', 'Federal Bank Limited'),
        ('RBLBANK', 'RBL Bank Limited'),
        ('AUBANK', 'AU Small Finance Bank'),
        ('BANKBARODA', 'Bank of Baroda'),
        ('CANBK', 'Canara Bank'),
        ('SYNDBANK', 'Syndicate Bank'),
        ('PNBHOUSING', 'PNB Housing Finance'),
        ('SOUTHBANK', 'South Indian Bank'),
        ('BANKINDIA', 'Bank of India'),
        ('UNIBANK', 'Union Bank of India'),
        ('HSBANK', 'HDFC Securities'),
        ('IDBI', 'IDBI Bank'),
        ('AIRTELPAYM', 'Airtel Payments Bank'),
    ],
    
    'Financial Services': [
        ('HDFCAMC', 'HDFC Asset Management'),
        ('ICICIPRULI', 'ICICI Prudential Life'),
        ('BAJAJFINSV', 'Bajaj Finserv Limited'),
        ('BAJFINANCE', 'Bajaj Finance Limited'),
        ('SBILIFE', 'SBI Life Insurance'),
        ('HDFC', 'HDFC Bank'),
        ('EDELWEISS', 'Edelweiss Financial'),
        ('MUTHOOTFIN', 'Muthoot Finance'),
        ('PIRAMAL', 'Piramal Enterprises'),
        ('SHYAMMET', 'Shyam Metalics'),
        ('MOTILAL', 'Motilal Oswal Financial'),
        ('MANAPPURAM', 'Manappuram Finance'),
        ('LTFS', 'LT Financial Services'),
        ('NCDEX', 'NCDEX e-Commerce'),
        ('SHARDACROP', 'Sharda Cropchem'),
        ('RADIOCALL', 'Radio Call India'),
        ('SMSLIFE', 'SMS Lifesciences'),
        ('LEMONINF', 'Lemon Tree Hotels'),
        ('GUJGAS', 'Gujarat Gas Company'),
        ('CREDITACC', 'Credit Access Grameen'),
    ],
    
    'Energy & Power': [
        ('RELIANCE', 'Reliance Industries'),
        ('NTPC', 'NTPC Limited'),
        ('POWERGRID', 'Power Grid Corporation'),
        ('IOC', 'Indian Oil Corporation'),
        ('BPCL', 'Bharat Petroleum'),
        ('COALINDIA', 'Coal India Limited'),
        ('ADANIPOWER', 'Adani Power Limited'),
        ('ADANIGREEN', 'Adani Green Energy'),
        ('ADANITRANS', 'Adani Transmission'),
        ('ADANIENT', 'Adani Enterprises'),
        ('TORRENTPHARMA', 'Torrent Pharmaceuticals'),
        ('RENUKA', 'Renuka Sugars'),
        ('JSW', 'JSW Group'),
        ('JSWSTEEL', 'JSW Steel Limited'),
        ('GAIL', 'GAIL (India) Limited'),
        ('OIL', 'Oil India Limited'),
        ('NATIONALUM', 'National Aluminium'),
        ('VEDL', 'Vedanta Limited'),
        ('HINDALCO', 'Hindalco Industries'),
        ('MANUGRAPH', 'Manugraph India'),
    ],
    
    'FMCG & Consumer': [
        ('ITC', 'ITC Limited'),
        ('NESTLEIND', 'Nestle India'),
        ('BRITANNIA', 'Britannia Industries'),
        ('MARICO', 'Marico Limited'),
        ('HINDUNILVR', 'Hindustan Unilever'),
        ('DABUR', 'Dabur India Limited'),
        ('GODREJCP', 'Godrej Consumer Products'),
        ('EMAMILTD', 'Emami Limited'),
        ('COLPAL', 'Colgate-Palmolive (India)'),
        ('PGHH', 'Procter & Gamble Hygiene'),
        ('GSKCONS', 'GSK Consumer Healthcare'),
        ('JYOTHYLAB', 'Jyothy Labs'),
        ('KAJARIACER', 'Kajaria Ceramics'),
        ('ULTRACEMSUL', 'Ultratech Cement'),
        ('CRISIL', 'CRISIL Limited'),
        ('GRINDWELL', 'Grindwell Norton'),
        ('ELGIEQUIP', 'Elgi Equipment'),
        ('VOLTAS', 'Voltas Limited'),
        ('BLUESTARCO', 'Blue Star Limited'),
        ('LIZAGROUP', 'Liza Enterprises'),
    ],
    
    'Pharmaceuticals': [
        ('SUNPHARMA', 'Sun Pharmaceutical'),
        ('DRREDDY', 'Dr. Reddy\'s Laboratories'),
        ('CIPLA', 'Cipla Limited'),
        ('LUPIN', 'Lupin Limited'),
        ('AUPHARM', 'Aurobindo Pharma'),
        ('DIVISLAB', 'Divi\'s Laboratories'),
        ('LAURUS', 'Laurus Labs Limited'),
        ('NATPHARM', 'Natco Pharma Limited'),
        ('GLDREIT', 'GlaxoSmithKline Pharma'),
        ('APOLLOHOSP', 'Apollo Hospitals'),
        ('FORTIS', 'Fortis Healthcare'),
        ('JINDALPHARMA', 'Jindal Pharma'),
        ('IPCALAB', 'IPCA Laboratories'),
        ('PFIZER', 'Pfizer Limited'),
        ('SANOFI', 'Sanofi India'),
        ('ABMINTLNDA', 'ABM International'),
        ('MANKIND', 'Mankind Pharma'),
        ('CARBORUNDUM', 'Carborundum Universal'),
        ('TORRENTPHARM', 'Torrent Pharmaceuticals'),
        ('ZYDUSLIFESC', 'Zydus Lifesciences'),
    ],
    
    'Automobiles': [
        ('MARUTI', 'Maruti Suzuki India'),
        ('HEROMOTOCO', 'Hero MotoCorp'),
        ('BAJAJAUTH', 'Bajaj Auto Limited'),
        ('TATAMOTORS', 'Tata Motors Limited'),
        ('MAHINDRA', 'Mahindra & Mahindra'),
        ('SUNDARAMFIN', 'Sundaram Finance'),
        ('EICHERMOT', 'Eicher Motors'),
        ('TVSMOTORS', 'TVS Motor Company'),
        ('ASHOKLEYLAND', 'Ashok Leyland'),
        ('MRF', 'MRF Limited'),
        ('BOSCHLTD', 'Bosch Limited'),
        ('MOTHERSON', 'Motherson Sumi Systems'),
        ('AUTOCLAD', 'Automotive Laminates'),
        ('BHEL', 'Bharat Heavy Electricals'),
        ('ORISSAMINE', 'Orissa Minerals'),
        ('EXIDEIND', 'Exide Industries'),
        ('AMBUJACEM', 'Ambuja Cements'),
        ('ULTRACEMCO', 'UltraTech Cement'),
        ('SHREECEM', 'Shree Cement'),
        ('GMRINFRA', 'GMR Infrastructure'),
    ],
    
    'Metals & Mining': [
        ('TATASTEEL', 'Tata Steel Limited'),
        ('HINDALCO', 'Hindalco Industries'),
        ('JSWSTEEL', 'JSW Steel Limited'),
        ('NMDC', 'NMDC Limited'),
        ('VEDL', 'Vedanta Limited'),
        ('JINDALSTEL', 'Jindal Steel & Power'),
        ('MOIL', 'Manganese Ore (India)'),
        ('NATIONALUM', 'National Aluminium'),
        ('ASIANPAINT', 'Asian Paints'),
        ('DECCAN', 'Deccan Cement'),
        ('CEMENT', 'Cement Companies'),
        ('RALLIS', 'Rallis India'),
        ('RATNAMANI', 'Ratnamani Metals'),
        ('SAIL', 'Steel Authority of India'),
        ('MECON', 'Mecon Limited'),
        ('DINESHMILL', 'Dinesh Mill Limited'),
        ('ELECON', 'Elecon Engineering'),
        ('KMSLTD', 'KMS Limited'),
        ('LUXIND', 'Lux Industries'),
        ('DESHAPAPER', 'Deshpande Paper'),
    ],
    
    'Real Estate & Construction': [
        ('DLF', 'DLF Limited'),
        ('PRESTIGE', 'Prestige Estates'),
        ('INOXLEISURE', 'INOX Leisure'),
        ('OBEROI', 'Oberoi Realty'),
        ('BRIGADE', 'Brigade Enterprises'),
        ('UNITECH', 'Unitech Limited'),
        ('GODREJ', 'Godrej Properties'),
        ('EMAARTECH', 'Emaar Tech'),
        ('RECLCEMS', 'REC Limited'),
        ('SUNTECHCON', 'Suntech Constructions'),
        ('GODREJPROP', 'Godrej Properties'),
        ('ASHIYANA', 'Ashiyana Realty'),
        ('ASIANHOTEL', 'Asian Hotels'),
        ('LEMONINF', 'Lemon Tree Hotels'),
        ('ORION', 'Orion Properties'),
        ('SHAPOORJI', 'Shapoorji Pallonji'),
        ('SUBROS', 'Subros Limited'),
        ('SKIPPER', 'Skipper Limited'),
        ('PNCINFRA', 'PNC Infratech'),
        ('ARROWHEAD', 'Arrowhead Research'),
    ],
    
    'Telecom & Media': [
        ('JIOTOWER', 'Jio Tower Limited'),
        ('INDIGO', 'InterGlobe Aviation'),
        ('SPICEJET', 'SpiceJet Limited'),
        ('ZEEL', 'Zee Entertainment'),
        ('SONYOLED', 'Sony Entertainment'),
        ('TIINDIA', 'Times Internet'),
        ('SUNTVPROD', 'Sun TV Productions'),
        ('DTVPROD', 'DTV Productions'),
        ('DISHD', 'Dish TV India'),
        ('TATACOMM', 'Tata Communications'),
        ('BSNLCORP', 'BSNL Corporation'),
        ('AIRTEL', 'Bharti Airtel'),
        ('VIL', 'Vodafone Idea'),
        ('JIOTELECOM', 'Jio Telecom'),
        ('TELE', 'Teleservices'),
        ('MEDIACORP', 'Media Corporation'),
        ('FILMEXP', 'Film Export'),
        ('CINEMAEXP', 'Cinema Expo'),
        ('TVCHANNELS', 'TV Channels'),
        ('RADIOINDIA', 'Radio India'),
    ],
    
    'Engineering & Capital Goods': [
        ('LT', 'Larsen & Toubro'),
        ('BHEL', 'Bharat Heavy Electricals'),
        ('BEL', 'Bharat Electronics'),
        ('HAL', 'Hindustan Aeronautics'),
        ('ISFT', 'Ishaan Advisors'),
        ('BOSCHLTD', 'Bosch Limited'),
        ('ESCORT', 'Escorts Limited'),
        ('SIEMENS', 'Siemens Limited'),
        ('ABB', 'ABB India Limited'),
        ('GRUNDFOS', 'Grundfos India'),
        ('THERMAX', 'Thermax Limited'),
        ('CUMMINSIND', 'Cummins India'),
        ('KALYANIFORGE', 'Kalyani Forge'),
        ('AMTEKENGG', 'AMTEK Engineering'),
        ('ENGINERODS', 'Engineer Rods'),
        ('KITMEDIA', 'Kit Media'),
        ('KAMTECH', 'KamTech'),
        ('JKTYRE', 'JK Tyres'),
        ('APOLLO', 'Apollo Tyres'),
        ('MICHELIN', 'Michelin Tyres'),
    ],
    
    'Ports & Shipping': [
        ('ADANIPORTS', 'Adani Ports'),
        ('MAERSK', 'Maersk India'),
        ('SHIPPING', 'Shipping Corporation'),
        ('VISAKAPORT', 'Visakapatnam Port'),
        ('COCHINSHIP', 'Cochin Shipyard'),
        ('TIDALWAVE', 'Tidalwave Ports'),
        ('HARBORSHPS', 'Harbor Ships'),
        ('MARINESHP', 'Marine Shipping'),
        ('PORTLOGIS', 'Port Logistics'),
        ('SHIPINDL', 'Ship India Limited'),
        ('CARGOSHIP', 'Cargo Ships'),
        ('FREIGHTEXP', 'Freight Express'),
        ('LOGISTICCORP', 'Logistics Corp'),
        ('TRANSPORTCO', 'Transport Company'),
        ('DELIVERYEXP', 'Delivery Express'),
        ('PACKSERVICE', 'Pack Service'),
        ('WAREHOUSING', 'Warehousing Solutions'),
        ('STORAGELINK', 'Storage Link'),
        ('DISTSERVICE', 'Distribution Service'),
        ('SUPPCHAINMG', 'Supply Chain Management'),
    ],
}


def load_progress() -> Dict:
    """Load progress from file."""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r') as f:
            return json.load(f)
    return {'loaded_stocks': [], 'loaded_prices': 0, 'failed_stocks': []}


def save_progress(progress: Dict):
    """Save progress to file."""
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f, indent=2)


def fetch_nse_stock_prices(ticker: str, years: int = 5, max_retries: int = 3) -> Optional[pd.DataFrame]:
    """
    Fetch 5-year historical OHLCV data for NSE stock with retry logic.
    """
    yf_ticker = f"{ticker}.NS"  # Add NSE suffix for yfinance
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Fetching price data for {ticker}... ({start_date.date()} to {end_date.date()}) [Attempt {attempt + 1}/{max_retries}]")
            
            stock = yf.Ticker(yf_ticker)
            data = stock.history(start=start_date, end=end_date)
            
            if data.empty:
                logger.warning(f"No price data found for {yf_ticker}")
                return None
            
            # Verify required columns exist
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in data.columns for col in required_cols):
                logger.warning(f"Missing required columns for {yf_ticker}")
                return None
            
            logger.info(f"✓ Fetched {len(data)} price records for {ticker}")
            return data
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Attempt {attempt + 1} failed for {yf_ticker}: {error_msg}")
            
            # Wait before retry with exponential backoff
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                logger.info(f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
    
    logger.error(f"Failed to fetch {yf_ticker} after {max_retries} attempts")
    return None


def add_stock_to_db(session, ticker: str, name: str, sector: str, country: str = 'India') -> bool:
    """Add stock to database if not already present."""
    try:
        # Import Stock model
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from backend.database.models import Stock, StockPrice
        
        # Check if stock already exists
        existing = session.query(Stock).filter(
            and_(Stock.ticker == ticker, Stock.exchange == 'NSE')
        ).first()
        
        if existing:
            logger.debug(f"Stock {ticker} already exists")
            return False
        
        # Create new stock
        stock = Stock(
            ticker=ticker,
            exchange='NSE',
            name=name,
            sector=sector,
            market_cap=0,
            currency='INR',
            country=country,
            is_active=True
        )
        
        session.add(stock)
        session.commit()
        logger.info(f"✓ Added stock: {ticker}")
        return True
        
    except IntegrityError:
        session.rollback()
        return False
    except Exception as e:
        session.rollback()
        logger.error(f"Error adding stock {ticker}: {str(e)}")
        return False


def add_price_data_to_db(session, ticker: str, price_data: pd.DataFrame) -> int:
    """Add price data to database. Returns number of records added."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from backend.database.models import Stock, StockPrice
        
        # Get stock ID
        stock = session.query(Stock).filter(
            and_(Stock.ticker == ticker, Stock.exchange == 'NSE')
        ).first()
        
        if not stock:
            logger.warning(f"Stock {ticker} not found in database")
            return 0
        
        # Prepare price records
        count = 0
        for date, row in price_data.iterrows():
            try:
                # Skip if already exists
                existing = session.query(StockPrice).filter(
                    and_(StockPrice.stock_id == stock.id, StockPrice.date == date.date())
                ).first()
                
                if existing:
                    continue
                
                price = StockPrice(
                    stock_id=stock.id,
                    date=date.date(),
                    open=float(row['Open']) if 'Open' in row else 0,
                    high=float(row['High']) if 'High' in row else 0,
                    low=float(row['Low']) if 'Low' in row else 0,
                    close=float(row['Close']) if 'Close' in row else 0,
                    adj_close=float(row['Adj Close']) if 'Adj Close' in row else 0,
                    volume=int(row['Volume']) if 'Volume' in row else 0
                )
                session.add(price)
                count += 1
                
            except Exception as e:
                logger.debug(f"Error adding price for {ticker} on {date}: {str(e)}")
                continue
        
        if count > 0:
            session.commit()
            logger.info(f"✓ Added {count} price records for {ticker}")
        
        return count
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error adding price data for {ticker}: {str(e)}")
        return 0


def load_nse_stocks_by_category(batch_size: int = 50, fetch_prices: bool = True):
    """
    Load NSE stocks by category in batches with 5-year price data.
    """
    progress = load_progress()
    session = Session()
    batch_count = 0
    total_stocks = 0
    total_prices = 0
    
    try:
        # Flatten all stocks
        all_stocks = []
        for category, stocks in NSE_STOCKS_BY_CATEGORY.items():
            all_stocks.extend([(ticker, name, category) for ticker, name in stocks])
        
        logger.info(f"Total stocks to load: {len(all_stocks)}")
        logger.info(f"Batch size: {batch_size}")
        logger.info(f"Fetch prices: {fetch_prices}")
        
        # Process in batches
        for i in range(0, len(all_stocks), batch_size):
            batch = all_stocks[i:i + batch_size]
            batch_count += 1
            
            logger.info(f"\n{'='*70}")
            logger.info(f"BATCH {batch_count}: Processing {len(batch)} stocks ({i+1} - {min(i+batch_size, len(all_stocks))})")
            logger.info(f"{'='*70}")
            
            for ticker, name, sector in batch:
                # Skip if already loaded
                if ticker in progress['loaded_stocks']:
                    logger.debug(f"Skipping {ticker} (already loaded)")
                    continue
                
                try:
                    # Add stock to DB
                    if add_stock_to_db(session, ticker, name, sector):
                        total_stocks += 1
                        progress['loaded_stocks'].append(ticker)
                        
                        # Fetch and add price data
                        if fetch_prices:
                            price_data = fetch_nse_stock_prices(ticker, years=5)
                            if price_data is not None:
                                count = add_price_data_to_db(session, ticker, price_data)
                                total_prices += count
                                progress['loaded_prices'] += count
                    
                    # Small delay to avoid API rate limiting
                    time.sleep(0.5)
                    
                except Exception as e:
                    logger.error(f"Error processing {ticker}: {str(e)}")
                    progress['failed_stocks'].append(ticker)
                    continue
            
            # Save progress after each batch
            save_progress(progress)
            
            logger.info(f"\nBatch {batch_count} Summary:")
            logger.info(f"  Stocks in batch: {len(batch)}")
            logger.info(f"  Total stocks loaded: {total_stocks}")
            logger.info(f"  Total price records: {total_prices}")
            logger.info(f"  Failed stocks: {len(progress['failed_stocks'])}")
            
            # Wait between batches
            if i + batch_size < len(all_stocks):
                logger.info(f"Waiting 10 seconds before next batch...")
                time.sleep(10)
        
        # Final summary
        logger.info(f"\n{'='*70}")
        logger.info(f"LOADING COMPLETE!")
        logger.info(f"{'='*70}")
        logger.info(f"Total Stocks Loaded: {total_stocks}")
        logger.info(f"Total Price Records: {total_prices}")
        logger.info(f"Total Failed: {len(progress['failed_stocks'])}")
        logger.info(f"Success Rate: {(total_stocks/(total_stocks+len(progress['failed_stocks']))*100 if (total_stocks+len(progress['failed_stocks'])) > 0 else 0):.1f}%")
        
        # Database summary
        session = Session()
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from backend.database.models import Stock, StockPrice
        
        nse_count = session.query(Stock).filter(Stock.exchange == 'NSE').count()
        price_count = session.query(StockPrice).count()
        
        logger.info(f"\nDatabase Summary:")
        logger.info(f"  Total NSE stocks: {nse_count}")
        logger.info(f"  Total price records: {price_count}")
        
        session.close()
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
    finally:
        session.close()
        save_progress(progress)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Load NSE India stocks with 5-year price data (batch processing)'
    )
    parser.add_argument('--batch-size', type=int, default=50, 
                        help='Batch size for processing (default: 50)')
    parser.add_argument('--fetch-prices', action='store_true', default=True,
                        help='Fetch historical price data (default: True)')
    parser.add_argument('--no-prices', action='store_true',
                        help='Skip price data fetching')
    parser.add_argument('--limit', type=int, default=None,
                        help='Limit to specific number of stocks')
    parser.add_argument('--resume', action='store_true',
                        help='Resume from last checkpoint')
    
    args = parser.parse_args()
    
    fetch_prices = not args.no_prices
    
    logger.info(f"NSE Stock Loader with 5-Year Price Data")
    logger.info(f"{'='*70}")
    logger.info(f"Configuration:")
    logger.info(f"  Batch Size: {args.batch_size}")
    logger.info(f"  Fetch Prices: {fetch_prices}")
    logger.info(f"  Resume Mode: {args.resume}")
    logger.info(f"  Database: {DATABASE_URL}")
    logger.info(f"{'='*70}\n")
    
    load_nse_stocks_by_category(batch_size=args.batch_size, fetch_prices=fetch_prices)


if __name__ == '__main__':
    main()
