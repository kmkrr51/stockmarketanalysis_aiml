"""XGBoost Model"""

import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from typing import Dict, Tuple, Any
import logging

from ml_pipeline.base_model import BaseModel

logger = logging.getLogger(__name__)


class XGBoostModel(BaseModel):
    """XGBoost model for stock price prediction"""
    
    def __init__(self, n_estimators: int = 100, max_depth: int = 7, learning_rate: float = 0.1, random_state: int = 42):
        super().__init__(name="xgboost", model_type="ensemble")
        self.hyperparams = {
            'n_estimators': n_estimators,
            'max_depth': max_depth,
            'learning_rate': learning_rate,
            'random_state': random_state,
            'n_jobs': -1,
            'objective': 'reg:squarederror',
            'eval_metric': 'rmse'
        }
        self.model = xgb.XGBRegressor(**self.hyperparams)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, **kwargs) -> Dict[str, Any]:
        """
        Train XGBoost model
        
        Args:
            X_train: Feature matrix (n_samples, n_features)
            y_train: Target vector (n_samples,)
            **kwargs: Can include X_val, y_val for early stopping
        
        Returns:
            dict with training metrics
        """
        logger.info(f"Training {self.name}...")
        
        try:
            # Check for validation data
            eval_set = None
            if 'X_val' in kwargs and 'y_val' in kwargs:
                eval_set = [(kwargs['X_val'], kwargs['y_val'])]
            
            # Fit model
            self.model.fit(
                X_train, y_train,
                eval_set=eval_set,
                verbose=False
            )
            
            # Calculate training metrics
            y_pred_train = self.model.predict(X_train)
            mse = mean_squared_error(y_train, y_pred_train)
            mae = mean_absolute_error(y_train, y_pred_train)
            r2 = r2_score(y_train, y_pred_train)
            
            self.set_trained()
            
            # Feature importance
            feature_importance = self.model.feature_importances_
            top_features = sorted(enumerate(feature_importance), key=lambda x: x[1], reverse=True)[:5]
            
            metrics = {
                'mse': float(mse),
                'mae': float(mae),
                'r2': float(r2),
                'n_estimators': self.hyperparams['n_estimators'],
                'top_features': [(int(idx), float(imp)) for idx, imp in top_features]
            }
            
            logger.info(f"✅ {self.name} trained - MSE: {mse:.4f}, MAE: {mae:.4f}, R²: {r2:.4f}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌ Error training {self.name}: {str(e)}")
            return {}
    
    def predict(self, X: np.ndarray, forecast_horizon: int = 30) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Make predictions for future prices
        
        Args:
            X: Feature matrix for prediction
            forecast_horizon: Number of days to forecast
        
        Returns:
            Tuple of (predictions, upper_confidence, lower_confidence)
        """
        if not self.is_trained:
            logger.warning(f"{self.name} not trained yet")
            return np.array([]), np.array([]), np.array([])
        
        try:
            # Make predictions
            predictions = self.model.predict(X)
            
            # Calculate confidence intervals (using prediction std)
            std_dev = np.std(predictions) * 0.1  # 10% of std
            upper = predictions + (1.96 * std_dev)  # 95% CI
            lower = predictions - (1.96 * std_dev)
            
            return predictions, upper, lower
            
        except Exception as e:
            logger.error(f"❌ Error in {self.name} prediction: {str(e)}")
            return np.array([]), np.array([]), np.array([])
    
    def evaluate(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """
        Evaluate model performance
        
        Args:
            y_true: Actual values
            y_pred: Predicted values
        
        Returns:
            dict with evaluation metrics
        """
        try:
            mse = mean_squared_error(y_true, y_pred)
            mae = mean_absolute_error(y_true, y_pred)
            rmse = np.sqrt(mse)
            mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
            r2 = r2_score(y_true, y_pred)
            
            # Directional accuracy
            y_true_direction = np.diff(y_true) > 0
            y_pred_direction = np.diff(y_pred) > 0
            directional_accuracy = np.mean(y_true_direction == y_pred_direction) * 100
            
            return {
                'mse': float(mse),
                'mae': float(mae),
                'rmse': float(rmse),
                'mape': float(mape),
                'r2': float(r2),
                'directional_accuracy': float(directional_accuracy)
            }
            
        except Exception as e:
            logger.error(f"❌ Error evaluating {self.name}: {str(e)}")
            return {}
