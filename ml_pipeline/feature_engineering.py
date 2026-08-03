"""Feature engineering for stock price prediction"""

import numpy as np
import pandas as pd
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Calculates technical indicators and engineered features"""
    
    @staticmethod
    def calculate_sma(df: pd.DataFrame, window: int = 20) -> pd.Series:
        """Calculate Simple Moving Average"""
        return df['close'].rolling(window=window).mean()
    
    @staticmethod
    def calculate_ema(df: pd.DataFrame, window: int = 12) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return df['close'].ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(df: pd.DataFrame, window: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(df: pd.DataFrame) -> tuple:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_12 = df['close'].ewm(span=12, adjust=False).mean()
        ema_26 = df['close'].ewm(span=26, adjust=False).mean()
        
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        
        return macd, signal, histogram
    
    @staticmethod
    def calculate_bollinger_bands(df: pd.DataFrame, window: int = 20, num_std: float = 2) -> tuple:
        """Calculate Bollinger Bands"""
        sma = df['close'].rolling(window=window).mean()
        std = df['close'].rolling(window=window).std()
        
        upper = sma + (std * num_std)
        lower = sma - (std * num_std)
        
        return upper, sma, lower
    
    @staticmethod
    def calculate_atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        atr = true_range.rolling(window).mean()
        
        return atr
    
    @staticmethod
    def calculate_obv(df: pd.DataFrame) -> pd.Series:
        """Calculate On-Balance Volume"""
        obv = pd.Series(0, index=df.index)
        obv.iloc[0] = df['volume'].iloc[0]
        
        for i in range(1, len(df)):
            if df['close'].iloc[i] > df['close'].iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] + df['volume'].iloc[i]
            elif df['close'].iloc[i] < df['close'].iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] - df['volume'].iloc[i]
            else:
                obv.iloc[i] = obv.iloc[i-1]
        
        return obv
    
    @staticmethod
    def calculate_returns(df: pd.DataFrame, period: int = 1) -> pd.Series:
        """Calculate returns (percentage change)"""
        return df['close'].pct_change(period)
    
    @staticmethod
    def calculate_volatility(df: pd.DataFrame, window: int = 20) -> pd.Series:
        """Calculate rolling volatility (standard deviation of returns)"""
        returns = df['close'].pct_change()
        volatility = returns.rolling(window=window).std()
        return volatility
    
    @staticmethod
    def create_lag_features(df: pd.DataFrame, lags: list = [1, 5, 10]) -> pd.DataFrame:
        """Create lagged features (previous day prices)"""
        df_lagged = df.copy()
        
        for lag in lags:
            df_lagged[f'close_lag_{lag}'] = df['close'].shift(lag)
            df_lagged[f'volume_lag_{lag}'] = df['volume'].shift(lag)
        
        return df_lagged
    
    @staticmethod
    def create_rolling_features(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
        """Create rolling statistical features"""
        df_rolling = df.copy()
        
        df_rolling[f'rolling_mean_{window}'] = df['close'].rolling(window).mean()
        df_rolling[f'rolling_std_{window}'] = df['close'].rolling(window).std()
        df_rolling[f'rolling_min_{window}'] = df['close'].rolling(window).min()
        df_rolling[f'rolling_max_{window}'] = df['close'].rolling(window).max()
        
        return df_rolling
    
    @classmethod
    def engineer_features(cls, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create all technical indicators and features
        This is the main entry point for feature engineering
        """
        logger.info("Engineering features")
        
        df_features = df.copy()
        
        # Moving averages
        df_features['sma_20'] = cls.calculate_sma(df, 20)
        df_features['sma_50'] = cls.calculate_sma(df, 50)
        df_features['sma_200'] = cls.calculate_sma(df, 200)
        
        # Exponential moving averages
        df_features['ema_12'] = cls.calculate_ema(df, 12)
        df_features['ema_26'] = cls.calculate_ema(df, 26)
        
        # RSI
        df_features['rsi'] = cls.calculate_rsi(df, 14)
        
        # MACD
        macd, signal, hist = cls.calculate_macd(df)
        df_features['macd'] = macd
        df_features['macd_signal'] = signal
        df_features['macd_hist'] = hist
        
        # Bollinger Bands
        upper, middle, lower = cls.calculate_bollinger_bands(df, 20)
        df_features['bb_upper'] = upper
        df_features['bb_middle'] = middle
        df_features['bb_lower'] = lower
        
        # ATR
        df_features['atr'] = cls.calculate_atr(df, 14)
        
        # OBV
        df_features['obv'] = cls.calculate_obv(df)
        
        # Returns
        df_features['returns'] = cls.calculate_returns(df)
        df_features['returns_5'] = cls.calculate_returns(df, 5)
        
        # Volatility
        df_features['volatility'] = cls.calculate_volatility(df, 20)
        
        # Lag features
        df_features = cls.create_lag_features(df_features, [1, 5, 10])
        
        # Rolling features
        df_features = cls.create_rolling_features(df_features, 20)
        
        # Drop NaN rows (from lag/rolling calculations)
        df_features = df_features.dropna()
        
        logger.info(f"Created {len(df_features.columns)} features")
        
        return df_features
