"""ARIMA Model"""

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from typing import Dict, Tuple, Any, Optional
import logging
import warnings

from ml_pipeline.base_model import BaseModel

logger = logging.getLogger(__name__)
warnings.filterwarnings('ignore')


class ARIMAModel(BaseModel):
    """ARIMA model for stock price prediction"""
    
    def __init__(self, order: Tuple[int, int, int] = (1, 1, 1)):
        super().__init__(name="arima", model_type="timeseries")
        self.order = order
        self.hyperparams = {'order': order}
        self.y_series = None  # Store original series for prediction context
    
    def _find_optimal_order(self, y_series: pd.Series, max_p: int = 5, max_d: int = 2, max_q: int = 5) -> Tuple[int, int, int]:
        """Find optimal ARIMA order using AIC"""
        try:
            best_aic = np.inf
            best_order = (0, 1, 0)
            
            for p in range(max_p + 1):
                for d in range(max_d + 1):
                    for q in range(max_q + 1):
                        try:
                            model = ARIMA(y_series, order=(p, d, q))
                            fitted = model.fit()
                            if fitted.aic < best_aic:
                                best_aic = fitted.aic
                                best_order = (p, d, q)
                        except:
                            continue
            
            logger.info(f"Optimal ARIMA order: {best_order}")
            return best_order
            
        except Exception as e:
            logger.warning(f"Error finding optimal order: {str(e)}, using default")
            return (1, 1, 1)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, **kwargs) -> Dict[str, Any]:
        """
        Train ARIMA model
        
        Args:
            X_train: Not used (ARIMA is univariate)
            y_train: Time series values
        
        Returns:
            dict with training metrics
        """
        logger.info(f"Training {self.name}...")
        
        try:
            # Convert to pandas Series if needed
            if isinstance(y_train, np.ndarray):
                y_series = pd.Series(y_train)
            else:
                y_series = y_train
            
            self.y_series = y_series
            
            # Find optimal order if not specified
            if self.order == (1, 1, 1):
                self.order = self._find_optimal_order(y_series, max_p=3, max_d=2, max_q=3)
                self.hyperparams['order'] = self.order
            
            # Fit ARIMA model
            self.model = ARIMA(y_series, order=self.order).fit()
            
            # Get in-sample predictions
            y_pred_train = self.model.fittedvalues
            
            # Calculate metrics (handle NaN values from differencing)
            valid_idx = ~(np.isnan(y_pred_train) | np.isnan(y_train))
            mse = mean_squared_error(y_train[valid_idx], y_pred_train[valid_idx])
            mae = mean_absolute_error(y_train[valid_idx], y_pred_train[valid_idx])
            r2 = r2_score(y_train[valid_idx], y_pred_train[valid_idx])
            
            self.set_trained()
            
            metrics = {
                'mse': float(mse),
                'mae': float(mae),
                'r2': float(r2),
                'order': self.order,
                'aic': float(self.model.aic)
            }
            
            logger.info(f"✅ {self.name} trained - MSE: {mse:.4f}, MAE: {mae:.4f}, R²: {r2:.4f}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌ Error training {self.name}: {str(e)}")
            return {}
    
    def predict(self, X: np.ndarray, forecast_horizon: int = 30) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Make future predictions
        
        Args:
            X: Not used (univariate)
            forecast_horizon: Number of periods to forecast
        
        Returns:
            Tuple of (predictions, upper_confidence, lower_confidence)
        """
        if not self.is_trained or self.model is None:
            logger.warning(f"{self.name} not trained yet")
            return np.array([]), np.array([]), np.array([])
        
        try:
            # Get forecast
            forecast_result = self.model.get_forecast(steps=forecast_horizon)
            predictions = forecast_result.predicted_mean.values
            
            # Get confidence intervals
            conf_int = forecast_result.conf_int(alpha=0.05)
            upper = conf_int.iloc[:, 1].values
            lower = conf_int.iloc[:, 0].values
            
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
            # Handle NaN values
            valid_idx = ~(np.isnan(y_pred) | np.isnan(y_true))
            y_true_clean = y_true[valid_idx]
            y_pred_clean = y_pred[valid_idx]
            
            if len(y_true_clean) == 0:
                return {}
            
            mse = mean_squared_error(y_true_clean, y_pred_clean)
            mae = mean_absolute_error(y_true_clean, y_pred_clean)
            rmse = np.sqrt(mse)
            mape = np.mean(np.abs((y_true_clean - y_pred_clean) / y_true_clean)) * 100
            r2 = r2_score(y_true_clean, y_pred_clean)
            
            # Directional accuracy
            y_true_direction = np.diff(y_true_clean) > 0
            y_pred_direction = np.diff(y_pred_clean) > 0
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
