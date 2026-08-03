"""Prediction Service for generating predictions from models"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

from ml_pipeline.model_registry import get_model_registry
from ml_pipeline.feature_engineering import FeatureEngineer
from ml_pipeline.preprocessing import DataPreprocessor
from backend.database.models import Prediction, Stock, ModelEvaluation
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class PredictionService:
    """Service for generating and managing predictions"""
    
    def __init__(self):
        self.registry = get_model_registry()
        self.preprocessor = DataPreprocessor(test_split=0.2)
        self.feature_engineer = FeatureEngineer()
    
    def prepare_data_for_models(
        self,
        price_df: pd.DataFrame,
        train_window: int = 180,
        test_window: int = 30
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Dict]:
        """
        Prepare data for model training and testing
        
        Args:
            price_df: DataFrame with price data
            train_window: Days for training
            test_window: Days for testing/validation
        
        Returns:
            Tuple of (X_train, y_train, X_test, y_test, scaler_params)
        """
        logger.info(f"Preparing data - train_window: {train_window}, test_window: {test_window}")
        
        # Clean data
        df_clean = self.preprocessor.clean_data(price_df)
        
        # Engineer features
        df_features = self.feature_engineer.engineer_features(df_clean)
        
        # Normalize prices
        df_normalized, scaler_params = self.preprocessor.normalize_prices(df_features)
        
        # Split train/test
        split_idx = len(df_normalized) - test_window
        df_train = df_normalized.iloc[:split_idx]
        df_test = df_normalized.iloc[split_idx:]
        
        # Prepare feature matrix and target
        feature_cols = [col for col in df_normalized.columns if col not in ['date', 'close', 'open', 'high', 'low', 'volume']]
        
        X_train = df_train[feature_cols].values
        y_train = df_train['close'].values
        
        X_test = df_test[feature_cols].values
        y_test = df_test['close'].values
        
        logger.info(f"Data prepared - X_train: {X_train.shape}, X_test: {X_test.shape}")
        
        return X_train, y_train, X_test, y_test, scaler_params
    
    def run_predictions(
        self,
        ticker: str,
        price_df: pd.DataFrame,
        train_window: int = 180,
        forecast_horizon: int = 30,
        model_names: List[str] = None,
        db: Optional[Session] = None
    ) -> Dict:
        """
        Run predictions for a stock using multiple models
        
        Args:
            ticker: Stock ticker
            price_df: Price data
            train_window: Days for training
            forecast_horizon: Days to forecast
            model_names: List of models to use
            db: Database session
        
        Returns:
            Dictionary with predictions from all models
        """
        if model_names is None:
            model_names = ['linear_regression', 'random_forest', 'xgboost']
        
        logger.info(f"Running predictions for {ticker} with {len(model_names)} models")
        
        try:
            # Prepare data
            X_train, y_train, X_test, y_test, scaler_params = self.prepare_data_for_models(
                price_df, train_window, forecast_horizon
            )
            
            results = {
                'ticker': ticker,
                'timestamp': datetime.utcnow().isoformat(),
                'predictions': {},
                'metrics': {},
                'best_model': None,
                'best_mape': float('inf')
            }
            
            # Run each model
            for model_name in model_names:
                try:
                    logger.info(f"Running {model_name}...")
                    
                    model = self.registry.get_model(model_name)
                    if not model:
                        logger.warning(f"Model {model_name} not found")
                        continue
                    
                    # Train model
                    if not model.is_trained:
                        if model_name == 'arima':
                            # ARIMA only needs y_train
                            model.train(None, y_train)
                        else:
                            model.train(X_train, y_train, X_val=X_test, y_val=y_test)
                    
                    # Make predictions
                    if model_name == 'arima':
                        predictions, upper, lower = model.predict(None, forecast_horizon)
                    else:
                        predictions, upper, lower = model.predict(X_test, forecast_horizon)
                    
                    # Evaluate on test set
                    test_pred, _, _ = model.predict(X_test if model_name != 'arima' else None, len(y_test))
                    metrics = model.evaluate(y_test, test_pred)
                    
                    # Denormalize predictions
                    predictions_denorm = self.preprocessor.denormalize_prices(predictions, scaler_params, 'close')
                    upper_denorm = self.preprocessor.denormalize_prices(upper, scaler_params, 'close')
                    lower_denorm = self.preprocessor.denormalize_prices(lower, scaler_params, 'close')
                    
                    results['predictions'][model_name] = {
                        'values': predictions_denorm.tolist() if len(predictions_denorm) > 0 else [],
                        'upper_confidence': upper_denorm.tolist() if len(upper_denorm) > 0 else [],
                        'lower_confidence': lower_denorm.tolist() if len(lower_denorm) > 0 else []
                    }
                    
                    results['metrics'][model_name] = metrics
                    
                    # Track best model
                    mape = metrics.get('mape', float('inf'))
                    if mape < results['best_mape']:
                        results['best_mape'] = mape
                        results['best_model'] = model_name
                    
                    logger.info(f"✅ {model_name} completed - MAPE: {mape:.2f}%")
                    
                except Exception as e:
                    logger.error(f"❌ Error running {model_name}: {str(e)}")
                    results['metrics'][model_name] = {'error': str(e)}
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error in run_predictions: {str(e)}")
            return {
                'ticker': ticker,
                'error': str(e),
                'predictions': {},
                'metrics': {}
            }
    
    def get_model_comparison(
        self,
        ticker: str,
        db: Session,
        days: int = 30
    ) -> Dict:
        """
        Get model comparison for a stock
        
        Args:
            ticker: Stock ticker
            db: Database session
            days: Number of days to look back
        
        Returns:
            Comparison data ranked by MAPE
        """
        try:
            stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
            if not stock:
                return {'error': f'Stock {ticker} not found'}
            
            # Get recent evaluations
            cutoff_date = datetime.utcnow().date() - timedelta(days=days)
            
            evaluations = db.query(ModelEvaluation).filter(
                ModelEvaluation.stock_id == stock.id,
                ModelEvaluation.eval_date >= cutoff_date
            ).all()
            
            # Group by model and get latest
            model_evals = {}
            for eval_obj in evaluations:
                model_id = eval_obj.model_id
                if model_id not in model_evals or eval_obj.eval_date > model_evals[model_id]['eval_date']:
                    model_evals[model_id] = eval_obj
            
            # Format response
            comparison = []
            for model_id, eval_obj in model_evals.items():
                comparison.append({
                    'model_id': model_id,
                    'mse': float(eval_obj.mse) if eval_obj.mse else None,
                    'mae': float(eval_obj.mae) if eval_obj.mae else None,
                    'rmse': float(eval_obj.rmse) if eval_obj.rmse else None,
                    'mape': float(eval_obj.mape) if eval_obj.mape else None,
                    'r2': float(eval_obj.r_squared) if eval_obj.r_squared else None,
                    'directional_accuracy': float(eval_obj.directional_accuracy) if eval_obj.directional_accuracy else None,
                    'eval_date': eval_obj.eval_date.isoformat()
                })
            
            # Sort by MAPE
            comparison.sort(key=lambda x: x['mape'] if x['mape'] is not None else float('inf'))
            
            return {
                'ticker': ticker,
                'comparison': comparison,
                'best_model': comparison[0] if comparison else None
            }
            
        except Exception as e:
            logger.error(f"❌ Error in get_model_comparison: {str(e)}")
            return {'error': str(e)}
