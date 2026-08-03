"""Data fetching and caching utilities"""

import pandas as pd
import logging
from typing import Optional, Tuple, Literal
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class DataFetcher:
    """Fetch stock data from various sources"""
    
    # NSE-supported exchanges
    NSE_EXCHANGES = ["NSE", "BSE"]
    
    @staticmethod
    def normalize_ticker(ticker: str, exchange: str = "NYSE") -> str:
        """
        Normalize ticker symbol for yfinance
        
        Args:
            ticker: Stock ticker (e.g., 'INFY', 'AAPL')
            exchange: Exchange ('NYSE', 'NASDAQ', 'NSE', 'BSE')
        
        Returns:
            Normalized ticker for yfinance (e.g., 'INFY.NS', 'AAPL')
        """
        ticker = ticker.upper().strip()
        
        if exchange.upper() == "NSE":
            if not ticker.endswith(".NS"):
                ticker = f"{ticker}.NS"
        elif exchange.upper() == "BSE":
            if not ticker.endswith(".BO"):
                ticker = f"{ticker}.BO"
        
        return ticker
    
    @staticmethod
    def fetch_yfinance(
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        exchange: str = "NYSE",
        years: int = 1
    ) -> pd.DataFrame:
        """
        Fetch historical stock data from Yahoo Finance
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'INFY', 'TCS')
            start_date: Start date (YYYY-MM-DD), overrides years parameter
            end_date: End date (YYYY-MM-DD), default today
            exchange: Exchange ('NYSE', 'NASDAQ', 'NSE', 'BSE')
            years: Number of years of historical data (default 1, can be up to 5)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            import yfinance as yf
            
            # Normalize ticker for exchange
            normalized_ticker = DataFetcher.normalize_ticker(ticker, exchange)
            
            if end_date is None:
                end_date = datetime.utcnow().date()
            
            if start_date is None:
                # Use years parameter (max 5 years = ~1825 days)
                years = min(max(years, 1), 5)  # Clamp between 1-5 years
                start_date = (datetime.utcnow() - timedelta(days=365*years)).date()
            
            logger.info(f"📊 Fetching {normalized_ticker} ({exchange}) from {start_date} to {end_date}")
            
            data = yf.download(normalized_ticker, start=start_date, end=end_date, progress=False)
            
            if data.empty:
                logger.error(f"❌ No data found for {normalized_ticker}")
                return pd.DataFrame()
            
            # Rename columns to lowercase
            data.columns = data.columns.str.lower()
            data = data.reset_index()
            
            logger.info(f"✅ Fetched {len(data)} rows for {normalized_ticker} ({len(data)} trading days)")
            
            return data
            
        except Exception as e:
            logger.error(f"❌ Error fetching data for {ticker} on {exchange}: {str(e)}")
            return pd.DataFrame()
    
    @staticmethod
    def fetch_nse_stock(
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        years: int = 5
    ) -> pd.DataFrame:
        """
        Fetch NSE (National Stock Exchange of India) stock data
        
        Args:
            ticker: NSE ticker (e.g., 'INFY', 'TCS', 'WIPRO')
            start_date: Start date (YYYY-MM-DD), overrides years parameter
            end_date: End date (YYYY-MM-DD), default today
            years: Number of years of historical data (default 5)
        
        Returns:
            DataFrame with OHLCV data
        
        Example:
            >>> df = DataFetcher.fetch_nse_stock('INFY', years=5)
            >>> print(f"Fetched {len(df)} rows for Infosys")
        """
        return DataFetcher.fetch_yfinance(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
            exchange="NSE",
            years=years
        )
    
    @staticmethod
    def fetch_bse_stock(
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        years: int = 5
    ) -> pd.DataFrame:
        """
        Fetch BSE (Bombay Stock Exchange) stock data
        
        Args:
            ticker: BSE ticker (e.g., '500570', '500685')
            start_date: Start date (YYYY-MM-DD), overrides years parameter
            end_date: End date (YYYY-MM-DD), default today
            years: Number of years of historical data (default 5)
        
        Returns:
            DataFrame with OHLCV data
        """
        return DataFetcher.fetch_yfinance(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
            exchange="BSE",
            years=years
        )
    
    @staticmethod
    def fetch_bulk_nse_stocks(
        tickers: list,
        years: int = 5,
        on_error: Literal["skip", "raise"] = "skip"
    ) -> dict:
        """
        Fetch multiple NSE stocks at once
        
        Args:
            tickers: List of NSE tickers (e.g., ['INFY', 'TCS', 'WIPRO'])
            years: Number of years of historical data
            on_error: 'skip' to skip failed tickers, 'raise' to throw exception
        
        Returns:
            Dictionary with ticker as key and DataFrame as value
        
        Example:
            >>> tickers = ['INFY', 'TCS', 'WIPRO', 'HCLTECH', 'RELIANCE']
            >>> data = DataFetcher.fetch_bulk_nse_stocks(tickers, years=5)
            >>> for ticker, df in data.items():
            ...     print(f"{ticker}: {len(df)} rows")
        """
        results = {}
        errors = {}
        
        logger.info(f"📊 Fetching {len(tickers)} NSE stocks for {years} years...")
        
        for ticker in tickers:
            try:
                df = DataFetcher.fetch_nse_stock(ticker, years=years)
                if not df.empty:
                    results[ticker] = df
                    logger.info(f"✅ {ticker}: {len(df)} rows")
                else:
                    if on_error == "raise":
                        raise Exception(f"No data for {ticker}")
                    errors[ticker] = "No data found"
                    logger.warning(f"⚠️ {ticker}: No data found")
            except Exception as e:
                if on_error == "raise":
                    raise
                errors[ticker] = str(e)
                logger.error(f"❌ {ticker}: {str(e)}")
        
        logger.info(f"📊 Summary: {len(results)} succeeded, {len(errors)} failed")
        
        return results
    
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
