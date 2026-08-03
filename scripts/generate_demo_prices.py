#!/usr/bin/env python3
"""
Generate realistic demo/synthetic stock price data
Useful for testing when real API data is unavailable
"""

import os
import sys
import time
import logging
from datetime import datetime, timedelta
import random
from typing import List, Dict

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


def generate_realistic_prices(base_price: float, num_days: int = 1250) -> List[Dict]:
    """
    Generate realistic OHLCV prices with random walk
    
    Args:
        base_price: Starting price point
        num_days: Number of trading days to generate (~5 years)
    
    Returns:
        List of daily price dictionaries
    """
    prices = []
    current_price = base_price
    
    # Volatility parameters
    daily_return_std = 0.015  # 1.5% daily volatility
    drift = 0.0001  # Small positive drift
    
    for i in range(num_days):
        # Random walk with drift (geometric Brownian motion simulation)
        random_return = random.gauss(drift, daily_return_std)
        current_price = current_price * (1 + random_return)
        
        # Ensure positive price
        current_price = max(current_price, 10)
        
        # Add intraday volatility
        high_pct = random.uniform(0, 0.02)
        low_pct = random.uniform(0, 0.02)
        close_pct = random.uniform(-0.01, 0.01)
        
        open_price = current_price
        high_price = current_price * (1 + high_pct)
        low_price = current_price * (1 - low_pct)
        close_price = current_price * (1 + close_pct)
        
        # Volume based on price level (higher prices tend to have lower volumes)
        base_volume = 1000000 + (base_price * 10000)
        volume = int(base_volume * random.uniform(0.8, 1.5))
        
        # Date (working backwards from today)
        date = datetime.now() - timedelta(days=num_days - i)
        
        prices.append({
            'date': date.date(),
            'open': round(open_price, 2),
            'high': round(high_price, 2),
            'low': round(low_price, 2),
            'close': round(close_price, 2),
            'adj_close': round(close_price, 2),  # For simplicity, same as close
            'volume': volume
        })
    
    return prices


def load_demo_prices_for_stock(session, stock_id: int, ticker: str, base_price: float) -> int:
    """Load generated demo prices for a single stock"""
    try:
        # Generate prices
        price_data = generate_realistic_prices(base_price)
        
        loaded = 0
        for price_dict in price_data:
            try:
                # Check if already exists
                existing = session.query(StockPrice).filter(
                    and_(
                        StockPrice.stock_id == stock_id,
                        StockPrice.date == price_dict['date']
                    )
                ).first()
                
                if existing:
                    continue
                
                # Create price record
                price_record = StockPrice(
                    stock_id=stock_id,
                    date=price_dict['date'],
                    open=price_dict['open'],
                    high=price_dict['high'],
                    low=price_dict['low'],
                    close=price_dict['close'],
                    adj_close=price_dict['adj_close'],
                    volume=price_dict['volume']
                )
                
                session.add(price_record)
                loaded += 1
                
            except Exception as e:
                logger.debug(f"Error processing price: {str(e)}")
                continue
        
        if loaded > 0:
            session.commit()
            logger.info(f"✓ Loaded {loaded} demo price records for {ticker}")
        
        return loaded
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error loading demo prices for {ticker}: {str(e)}")
        return 0


def load_demo_prices_for_all_stocks(base_price_range: tuple = (100, 5000)):
    """
    Load demo prices for all NSE stocks in database
    
    Args:
        base_price_range: (min_price, max_price) tuple for random base price
    """
    session = Session()
    
    try:
        # Get all NSE stocks
        nse_stocks = session.query(Stock).filter(Stock.exchange == 'NSE').all()
        logger.info(f"Generating demo prices for {len(nse_stocks)} NSE stocks")
        
        total_prices = 0
        successful = 0
        
        for idx, stock in enumerate(nse_stocks, 1):
            logger.info(f"[{idx}/{len(nse_stocks)}] Generating demo prices for {stock.ticker}...")
            
            try:
                # Assign random but realistic base price based on sector
                # Tech/IT stocks tend to be higher priced
                if stock.sector in ['IT Services', 'Pharma']:
                    min_price, max_price = 500, 5000
                elif stock.sector in ['Banking', 'FMCG', 'AUTOMOTIVE']:
                    min_price, max_price = 200, 3000
                else:
                    min_price, max_price = 100, 2000
                
                base_price = random.uniform(min_price, max_price)
                
                # Load demo prices
                loaded = load_demo_prices_for_stock(session, stock.id, stock.ticker, base_price)
                
                if loaded > 0:
                    total_prices += loaded
                    successful += 1
                
                # Progress every 10 stocks
                if idx % 10 == 0:
                    logger.info(f"  Progress: {idx}/{len(nse_stocks)} stocks processed")
                
            except Exception as e:
                logger.error(f"Error processing {stock.ticker}: {str(e)}")
        
        logger.info(f"\n{'='*60}")
        logger.info(f"DEMO PRICE GENERATION COMPLETE")
        logger.info(f"{'='*60}")
        logger.info(f"  Total stocks: {len(nse_stocks)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Total price records loaded: {total_prices}")
        logger.info(f"  Success rate: {(successful/len(nse_stocks)*100):.1f}%")
        logger.info(f"  Average records per stock: {int(total_prices/successful if successful > 0 else 0)}")
        logger.info(f"{'='*60}")
        
        return total_prices
        
    finally:
        session.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate demo stock prices")
    parser.add_argument("--min-price", type=float, default=100, help="Minimum base price")
    parser.add_argument("--max-price", type=float, default=5000, help="Maximum base price")
    
    args = parser.parse_args()
    
    logger.info("="*60)
    logger.info("DEMO STOCK PRICE GENERATOR")
    logger.info("="*60)
    logger.info("Generating realistic synthetic price data for all NSE stocks")
    logger.info("This data is for testing purposes only")
    logger.info("="*60)
    
    load_demo_prices_for_all_stocks((args.min_price, args.max_price))
