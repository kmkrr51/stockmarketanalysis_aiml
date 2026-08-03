"""Base model interface for ML models"""

from abc import ABC, abstractmethod
import numpy as np
import pandas as pd
from typing import Dict, Tuple, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BaseModel(ABC):
    """Abstract base class for all ML models"""
    
    def __init__(self, name: str, model_type: str):
        self.name = name
        self.model_type = model_type
        self.model = None
        self.is_trained = False
        self.last_trained = None
        self.hyperparams = {}
    
    @abstractmethod
    def train(self, X_train: np.ndarray, y_train: np.ndarray, **kwargs) -> Dict[str, Any]:
        """
        Train the model
        
        Returns:
            dict with training metrics
        """
        pass
    
    @abstractmethod
    def predict(self, X: np.ndarray, forecast_horizon: int = 30) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Make predictions
        
        Returns:
            Tuple of (predictions, upper_confidence, lower_confidence)
        """
        pass
    
    @abstractmethod
    def evaluate(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """
        Evaluate model performance
        
        Returns:
            dict with metrics (MSE, MAE, MAPE, R², etc.)
        """
        pass
    
    def save(self, filepath: str) -> bool:
        """Save model to disk"""
        try:
            import pickle
            with open(filepath, 'wb') as f:
                pickle.dump(self, f)
            logger.info(f"✅ Model {self.name} saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"❌ Error saving model {self.name}: {str(e)}")
            return False
    
    @staticmethod
    def load(filepath: str) -> 'BaseModel':
        """Load model from disk"""
        try:
            import pickle
            with open(filepath, 'rb') as f:
                model = pickle.load(f)
            logger.info(f"✅ Model loaded from {filepath}")
            return model
        except Exception as e:
            logger.error(f"❌ Error loading model from {filepath}: {str(e)}")
            return None
    
    def set_trained(self):
        """Mark model as trained"""
        self.is_trained = True
        self.last_trained = datetime.utcnow()
