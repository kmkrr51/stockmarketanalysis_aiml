"""Data fetching and caching utilities"""

import pandas as pd
import logging
from typing import Optional, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class DataFetcher:
    """Fetch stock data from various sources"""
    
    @staticmethod
    def fetch_yfinance(ticker: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Fetch historical stock data from Yahoo Finance
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL')
            start_date: Start date (YYYY-MM-DD), default 1 year ago
            end_date: End date (YYYY-MM-DD), default today
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            import yfinance as yf
            
            if end_date is None:
                end_date = datetime.utcnow().date()
            if start_date is None:
                start_date = (datetime.utcnow() - timedelta(days=365)).date()
            
            logger.info(f"Fetching {ticker} from {start_date} to {end_date}")
            
            data = yf.download(ticker, start=start_date, end=end_date, progress=False)
            
            if data.empty:
                logger.error(f"No data found for {ticker}")
                return pd.DataFrame()
            
            # Rename columns to lowercase
            data.columns = data.columns.str.lower()
            data = data.reset_index()
            
            logger.info(f"Fetched {len(data)} rows for {ticker}")
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            return pd.DataFrame()
    
    @staticmethod
    def validate_data(df: pd.DataFrame) -> Tuple[bool, str]:
        """
        Validate that fetched data has required columns and data integrity
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
        
        for col in required_columns:
            if col not in df.columns:
                return False, f"Missing required column: {col}"
        
        if len(df) == 0:
            return False, "DataFrame is empty"
        
        if df['close'].isnull().any():
            return False, "Found NaN values in close prices"
        
        return True, "Data validation passed"


class CacheManager:
    """Manage caching of stock data and predictions"""
    
    def __init__(self, ttl_seconds: int = 3600):
        """
        Initialize cache manager
        
        Args:
            ttl_seconds: Time-to-live for cached data in seconds
        """
        self.ttl_seconds = ttl_seconds
        self.cache = {}
    
    def get(self, key: str) -> Optional[object]:
        """Get value from cache if not expired"""
        if key not in self.cache:
            return None
        
        value, timestamp = self.cache[key]
        if datetime.utcnow() - timestamp > timedelta(seconds=self.ttl_seconds):
            del self.cache[key]
            return None
        
        logger.info(f"Cache hit for {key}")
        return value
    
    def set(self, key: str, value: object) -> None:
        """Set value in cache with timestamp"""
        self.cache[key] = (value, datetime.utcnow())
        logger.info(f"Cached {key}")
    
    def clear(self) -> None:
        """Clear entire cache"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def remove(self, key: str) -> None:
        """Remove specific key from cache"""
        if key in self.cache:
            del self.cache[key]
            logger.info(f"Removed {key} from cache")
