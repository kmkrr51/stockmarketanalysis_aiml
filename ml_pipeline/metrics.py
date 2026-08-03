"""Model evaluation metrics calculation"""

import numpy as np
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class ModelMetrics:
    """Calculate model performance metrics"""
    
    @staticmethod
    def calculate_mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Mean Squared Error"""
        return np.mean((y_true - y_pred) ** 2)
    
    @staticmethod
    def calculate_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Mean Absolute Error"""
        return np.mean(np.abs(y_true - y_pred))
    
    @staticmethod
    def calculate_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Root Mean Squared Error"""
        return np.sqrt(np.mean((y_true - y_pred) ** 2))
    
    @staticmethod
    def calculate_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Mean Absolute Percentage Error (%)"""
        # Avoid division by zero
        mask = y_true != 0
        return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    
    @staticmethod
    def calculate_r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """R² Score (Coefficient of Determination)"""
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        if ss_tot == 0:
            return 0.0
        return 1 - (ss_res / ss_tot)
    
    @staticmethod
    def calculate_directional_accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Percentage of correct direction predictions (%)"""
        y_true_direction = np.diff(y_true) > 0
        y_pred_direction = np.diff(y_pred) > 0
        return np.mean(y_true_direction == y_pred_direction) * 100
    
    @staticmethod
    def calculate_all_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculate all metrics at once"""
        try:
            metrics = {
                'mse': float(ModelMetrics.calculate_mse(y_true, y_pred)),
                'mae': float(ModelMetrics.calculate_mae(y_true, y_pred)),
                'rmse': float(ModelMetrics.calculate_rmse(y_true, y_pred)),
                'mape': float(ModelMetrics.calculate_mape(y_true, y_pred)),
                'r2': float(ModelMetrics.calculate_r2(y_true, y_pred)),
                'directional_accuracy': float(ModelMetrics.calculate_directional_accuracy(y_true, y_pred))
            }
            return metrics
        except Exception as e:
            logger.error(f"Error calculating metrics: {str(e)}")
            return {}
    
    @staticmethod
    def calculate_confidence_interval(predictions: np.ndarray, confidence: float = 0.95) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calculate confidence intervals for predictions
        
        Args:
            predictions: Array of predictions
            confidence: Confidence level (0.95 = 95%)
        
        Returns:
            Tuple of (upper_bound, lower_bound)
        """
        std_dev = np.std(predictions)
        z_score = 1.96 if confidence == 0.95 else 2.576  # Common z-scores
        margin = z_score * std_dev
        
        upper = predictions + margin
        lower = predictions - margin
        
        return upper, lower


# Ranking metrics for model comparison
class ModelRanking:
    """Rank models by various metrics"""
    
    @staticmethod
    def rank_by_mape(model_metrics: Dict[str, Dict]) -> list:
        """
        Rank models by MAPE (lower is better)
        
        Args:
            model_metrics: Dict of {model_name: {metric_name: value}}
        
        Returns:
            List of (model_name, mape) tuples, sorted ascending
        """
        rankings = []
        for model_name, metrics in model_metrics.items():
            mape = metrics.get('mape', float('inf'))
            rankings.append((model_name, mape))
        
        rankings.sort(key=lambda x: x[1])
        return rankings
    
    @staticmethod
    def rank_by_r2(model_metrics: Dict[str, Dict]) -> list:
        """
        Rank models by R² (higher is better)
        
        Args:
            model_metrics: Dict of {model_name: {metric_name: value}}
        
        Returns:
            List of (model_name, r2) tuples, sorted descending
        """
        rankings = []
        for model_name, metrics in model_metrics.items():
            r2 = metrics.get('r2', -float('inf'))
            rankings.append((model_name, r2))
        
        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings
    
    @staticmethod
    def rank_by_directional_accuracy(model_metrics: Dict[str, Dict]) -> list:
        """
        Rank models by directional accuracy (higher is better)
        
        Args:
            model_metrics: Dict of {model_name: {metric_name: value}}
        
        Returns:
            List of (model_name, accuracy) tuples, sorted descending
        """
        rankings = []
        for model_name, metrics in model_metrics.items():
            accuracy = metrics.get('directional_accuracy', 0)
            rankings.append((model_name, accuracy))
        
        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings
    
    @staticmethod
    def get_ensemble_prediction(predictions: Dict[str, np.ndarray], weights: Dict[str, float] = None) -> np.ndarray:
        """
        Combine predictions from multiple models using weighted average
        
        Args:
            predictions: Dict of {model_name: predictions}
            weights: Dict of {model_name: weight} (defaults to equal weight)
        
        Returns:
            Ensemble prediction
        """
        model_names = list(predictions.keys())
        
        if weights is None:
            weights = {name: 1.0 / len(model_names) for name in model_names}
        
        # Ensure all predictions have same length
        min_len = min(len(pred) for pred in predictions.values())
        
        ensemble = np.zeros(min_len)
        total_weight = 0
        
        for model_name, pred in predictions.items():
            weight = weights.get(model_name, 1.0 / len(model_names))
            ensemble += weight * pred[:min_len]
            total_weight += weight
        
        return ensemble / total_weight if total_weight > 0 else ensemble
