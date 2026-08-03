"""LSTM/GRU Neural Network Model"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, Sequential
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from typing import Dict, Tuple, Any, Optional
import logging

from ml_pipeline.base_model import BaseModel

logger = logging.getLogger(__name__)


class LSTMModel(BaseModel):
    """LSTM/GRU neural network model for stock price prediction"""
    
    def __init__(self, lstm_units: int = 64, dropout_rate: float = 0.2, epochs: int = 50):
        super().__init__(name="lstm", model_type="neural_network")
        self.lstm_units = lstm_units
        self.dropout_rate = dropout_rate
        self.epochs = epochs
        self.hyperparams = {
            'lstm_units': lstm_units,
            'dropout_rate': dropout_rate,
            'epochs': epochs
        }
        self.scaler_params = None
    
    def build_model(self, input_shape: int) -> Sequential:
        """
        Build LSTM model architecture
        
        Args:
            input_shape: Number of features
        
        Returns:
            Compiled Keras model
        """
        model = Sequential([
            layers.LSTM(self.lstm_units, return_sequences=True, input_shape=(None, input_shape)),
            layers.Dropout(self.dropout_rate),
            layers.LSTM(self.lstm_units // 2, return_sequences=False),
            layers.Dropout(self.dropout_rate),
            layers.Dense(32, activation='relu'),
            layers.Dense(16, activation='relu'),
            layers.Dense(1)  # Output layer for price prediction
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, **kwargs) -> Dict[str, Any]:
        """
        Train LSTM model
        
        Args:
            X_train: Sequence data (n_samples, sequence_length, n_features)
            y_train: Target values (n_samples,)
            **kwargs: Can include X_val, y_val for validation
        
        Returns:
            dict with training metrics
        """
        logger.info(f"Training {self.name}...")
        
        try:
            # Build model
            if len(X_train.shape) == 2:
                # Reshape for LSTM if needed (add sequence dimension)
                X_train = np.expand_dims(X_train, axis=1)
            
            input_shape = X_train.shape[2] if len(X_train.shape) == 3 else 1
            self.model = self.build_model(input_shape)
            
            # Prepare validation data
            validation_data = None
            if 'X_val' in kwargs and 'y_val' in kwargs:
                X_val = kwargs['X_val']
                if len(X_val.shape) == 2:
                    X_val = np.expand_dims(X_val, axis=1)
                validation_data = (X_val, kwargs['y_val'])
            
            # Train model
            history = self.model.fit(
                X_train, y_train,
                epochs=self.epochs,
                batch_size=32,
                validation_data=validation_data,
                verbose=0
            )
            
            # Get final metrics
            y_pred_train = self.model.predict(X_train, verbose=0).flatten()
            mse = mean_squared_error(y_train, y_pred_train)
            mae = mean_absolute_error(y_train, y_pred_train)
            r2 = r2_score(y_train, y_pred_train)
            
            self.set_trained()
            
            metrics = {
                'mse': float(mse),
                'mae': float(mae),
                'r2': float(r2),
                'final_loss': float(history.history['loss'][-1]),
                'final_val_loss': float(history.history.get('val_loss', [0])[-1])
            }
            
            logger.info(f"✅ {self.name} trained - MSE: {mse:.4f}, MAE: {mae:.4f}, R²: {r2:.4f}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌ Error training {self.name}: {str(e)}")
            return {}
    
    def predict(self, X: np.ndarray, forecast_horizon: int = 30) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Make predictions
        
        Args:
            X: Input sequences
            forecast_horizon: Number of steps to forecast
        
        Returns:
            Tuple of (predictions, upper_confidence, lower_confidence)
        """
        if not self.is_trained or self.model is None:
            logger.warning(f"{self.name} not trained yet")
            return np.array([]), np.array([]), np.array([])
        
        try:
            # Reshape if needed
            if len(X.shape) == 2:
                X = np.expand_dims(X, axis=1)
            
            # Make predictions
            predictions = self.model.predict(X, verbose=0).flatten()
            
            # Calculate confidence intervals using MC dropout
            n_iterations = 10
            predictions_mc = []
            
            for _ in range(n_iterations):
                pred = self.model.predict(X, verbose=0).flatten()
                predictions_mc.append(pred)
            
            predictions_mc = np.array(predictions_mc)
            std_dev = np.std(predictions_mc, axis=0)
            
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
    
    def save(self, filepath: str) -> bool:
        """Save model to disk"""
        try:
            if self.model is not None:
                self.model.save(filepath)
            logger.info(f"✅ Model {self.name} saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"❌ Error saving model {self.name}: {str(e)}")
            return False
    
    @staticmethod
    def load(filepath: str) -> 'LSTMModel':
        """Load model from disk"""
        try:
            model_instance = LSTMModel()
            model_instance.model = keras.models.load_model(filepath)
            model_instance.is_trained = True
            logger.info(f"✅ Model loaded from {filepath}")
            return model_instance
        except Exception as e:
            logger.error(f"❌ Error loading model from {filepath}: {str(e)}")
            return None
