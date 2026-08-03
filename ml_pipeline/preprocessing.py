"""Data preprocessing pipeline"""

import numpy as np
import pandas as pd
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


class DataPreprocessor:
    """Handles data cleaning, normalization, and preparation"""
    
    def __init__(self, test_split: float = 0.2):
        self.test_split = test_split
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean stock price data
        - Remove duplicates
        - Handle missing values
        - Validate data integrity
        """
        logger.info(f"Cleaning data: {len(df)} rows")
        
        # Drop duplicates
        df = df.drop_duplicates(subset=['date'], keep='last')
        
        # Sort by date
        df = df.sort_values('date')
        
        # Handle missing values
        # Forward fill for small gaps
        df = df.fillna(method='ffill', limit=5)
        
        # Drop rows with remaining NaN
        df = df.dropna(subset=['close', 'high', 'low', 'open', 'volume'])
        
        # Remove zero volume days
        df = df[df['volume'] > 0]
        
        # Validate price relationships
        df = df[(df['high'] >= df['low']) & 
                (df['high'] >= df['close']) & 
                (df['low'] <= df['close'])]
        
        logger.info(f"After cleaning: {len(df)} rows")
        return df
    
    def normalize_prices(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
        """
        Normalize price data to [0, 1] range
        Returns normalized dataframe and scaler parameters
        """
        logger.info("Normalizing prices")
        
        price_columns = ['open', 'high', 'low', 'close']
        scaler_params = {}
        
        df_normalized = df.copy()
        
        for col in price_columns:
            min_val = df[col].min()
            max_val = df[col].max()
            
            if max_val != min_val:
                df_normalized[col] = (df[col] - min_val) / (max_val - min_val)
                scaler_params[col] = {'min': min_val, 'max': max_val}
            else:
                scaler_params[col] = {'min': min_val, 'max': max_val}
        
        return df_normalized, scaler_params
    
    def denormalize_prices(self, prices: np.ndarray, scaler_params: dict, column: str = 'close') -> np.ndarray:
        """Reverse normalization to get actual prices"""
        if column not in scaler_params:
            return prices
        
        params = scaler_params[column]
        return prices * (params['max'] - params['min']) + params['min']
    
    def train_test_split(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Split data into training and testing sets"""
        split_idx = int(len(df) * (1 - self.test_split))
        train = df.iloc[:split_idx]
        test = df.iloc[split_idx:]
        
        logger.info(f"Train/Test split: {len(train)} / {len(test)}")
        return train, test
