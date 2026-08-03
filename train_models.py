"""Model training script"""

import logging
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from ml_pipeline.data_fetcher import DataFetcher
from ml_pipeline.preprocessing import DataPreprocessor
from ml_pipeline.feature_engineering import FeatureEngineer
from ml_pipeline.model_registry import get_model_registry
from ml_pipeline.metrics import ModelMetrics
from backend.database.db import SessionLocal
from backend.database.models import Stock, Model, ModelEvaluation
from datetime import datetime

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def train_models_on_stock(ticker: str = "AAPL", days: int = 365, train_window: int = 180):
    """
    Train all models on a single stock
    
    Args:
        ticker: Stock ticker
        days: Number of days of historical data
        train_window: Number of days for training
    """
    logger.info(f"🚀 Starting model training for {ticker}")
    
    # Fetch data
    logger.info(f"📥 Fetching {days} days of data for {ticker}...")
    data_fetcher = DataFetcher()
    price_data = data_fetcher.fetch_yfinance(ticker, days=days)
    
    if price_data.empty:
        logger.error(f"❌ No data available for {ticker}")
        return False
    
    # Preprocess
    logger.info("🔄 Preprocessing data...")
    preprocessor = DataPreprocessor()
    df_clean = preprocessor.clean_data(price_data)
    
    logger.info("🔧 Engineering features...")
    feature_engineer = FeatureEngineer()
    df_features = feature_engineer.engineer_features(df_clean)
    
    df_normalized, scaler_params = preprocessor.normalize_prices(df_features)
    
    # Split data
    test_window = 30
    split_idx = len(df_normalized) - test_window
    
    feature_cols = [col for col in df_normalized.columns if col not in ['date', 'close', 'open', 'high', 'low', 'volume']]
    
    X_train = df_normalized.iloc[:split_idx][feature_cols].values
    y_train = df_normalized.iloc[:split_idx]['close'].values
    
    X_test = df_normalized.iloc[split_idx:][feature_cols].values
    y_test = df_normalized.iloc[split_idx:]['close'].values
    
    logger.info(f"📊 Data split - Train: {X_train.shape}, Test: {X_test.shape}")
    
    # Get model registry
    registry = get_model_registry()
    
    # Train each model
    db = SessionLocal()
    results = {}
    
    for model_name, model in registry.models.items():
        try:
            logger.info(f"\n🎯 Training {model_name}...")
            
            # Train
            if model_name == 'arima':
                train_metrics = model.train(None, y_train)
            else:
                train_metrics = model.train(X_train, y_train, X_val=X_test, y_val=y_test)
            
            logger.info(f"  ✅ Training complete - Metrics: {train_metrics}")
            
            # Evaluate on test set
            if model_name == 'arima':
                test_pred, _, _ = model.predict(None, len(y_test))
            else:
                test_pred, _, _ = model.predict(X_test, len(y_test))
            
            # Denormalize for metrics
            test_pred_denorm = preprocessor.denormalize_prices(test_pred, scaler_params, 'close')
            y_test_denorm = preprocessor.denormalize_prices(y_test, scaler_params, 'close')
            
            eval_metrics = model.evaluate(y_test_denorm, test_pred_denorm)
            logger.info(f"  📈 Evaluation - MAPE: {eval_metrics.get('mape', 0):.2f}%")
            
            results[model_name] = {
                'train_metrics': train_metrics,
                'eval_metrics': eval_metrics
            }
            
            # Save model
            model.save(f"models/{model_name}.pkl")
            
            # Store in database
            stock_obj = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
            model_obj = db.query(Model).filter(Model.name == model_name).first()
            
            if stock_obj and model_obj:
                evaluation = ModelEvaluation(
                    stock_id=stock_obj.id,
                    model_id=model_obj.id,
                    eval_date=datetime.utcnow().date(),
                    mse=eval_metrics.get('mse'),
                    mae=eval_metrics.get('mae'),
                    rmse=eval_metrics.get('rmse'),
                    mape=eval_metrics.get('mape'),
                    r_squared=eval_metrics.get('r2'),
                    directional_accuracy=eval_metrics.get('directional_accuracy')
                )
                db.add(evaluation)
                
                # Update last_trained
                model_obj.last_trained = datetime.utcnow()
                db.commit()
        
        except Exception as e:
            logger.error(f"  ❌ Error training {model_name}: {str(e)}")
            results[model_name] = {'error': str(e)}
    
    db.close()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("📊 TRAINING SUMMARY")
    logger.info("="*60)
    
    for model_name, result in results.items():
        if 'error' not in result:
            eval_metrics = result['eval_metrics']
            logger.info(f"\n{model_name.upper()}:")
            logger.info(f"  MAPE:  {eval_metrics.get('mape', 0):.2f}%")
            logger.info(f"  RMSE:  {eval_metrics.get('rmse', 0):.4f}")
            logger.info(f"  R²:    {eval_metrics.get('r2', 0):.4f}")
            logger.info(f"  Dir.Acc: {eval_metrics.get('directional_accuracy', 0):.2f}%")
        else:
            logger.error(f"\n{model_name.upper()}: {result['error']}")
    
    logger.info("="*60)
    logger.info("✅ Model training completed!")
    logger.info("="*60)
    
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train ML models")
    parser.add_argument("--ticker", type=str, default="AAPL", help="Stock ticker")
    parser.add_argument("--days", type=int, default=365, help="Days of historical data")
    parser.add_argument("--train-window", type=int, default=180, help="Training window")
    
    args = parser.parse_args()
    
    train_models_on_stock(args.ticker, args.days, args.train_window)
