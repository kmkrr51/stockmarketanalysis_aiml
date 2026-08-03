"""Celery task definitions for async prediction processing"""

import logging
from datetime import datetime
from sqlalchemy.orm import Session
from backend.database.db import SessionLocal
from backend.database.models import Prediction, ModelEvaluation, Stock, Model
from ml_pipeline.prediction_service import PredictionService
from ml_pipeline.data_fetcher import DataFetcher

logger = logging.getLogger(__name__)

# Initialize prediction service
prediction_service = PredictionService()


def run_prediction_task(
    prediction_id: int,
    ticker: str,
    train_window: int,
    forecast_horizon: int,
    model_names: list
):
    """
    Async task to run predictions
    
    Args:
        prediction_id: Prediction record ID
        ticker: Stock ticker
        train_window: Training window in days
        forecast_horizon: Forecast horizon in days
        model_names: List of model names to use
    """
    db = SessionLocal()
    
    try:
        logger.info(f"🔄 Starting prediction task for {ticker} - ID: {prediction_id}")
        
        # Update status to processing
        prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
        if not prediction:
            logger.error(f"Prediction {prediction_id} not found")
            return
        
        prediction.status = "processing"
        db.commit()
        
        # Fetch stock data
        data_fetcher = DataFetcher()
        price_data = data_fetcher.fetch_yfinance(ticker, days=train_window + forecast_horizon)
        
        if price_data.empty:
            raise Exception(f"No data found for {ticker}")
        
        # Run predictions
        start_time = datetime.utcnow()
        results = prediction_service.run_predictions(
            ticker, price_data, train_window, forecast_horizon, model_names, db
        )
        execution_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Store results
        prediction.status = "completed"
        prediction.execution_time_ms = execution_time
        
        # Save individual predictions
        from backend.database.models import Prediction, ModelEvaluation
        
        stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
        
        for model_name, pred_data in results.get('predictions', {}).items():
            model = db.query(Model).filter(Model.name == model_name).first()
            
            if model and pred_data.get('values'):
                prediction_record = Prediction(
                    stock_id=stock.id,
                    model_id=model.id,
                    train_window=train_window,
                    forecast_horizon=forecast_horizon,
                    prediction_date=datetime.utcnow().date(),
                    predictions=pred_data['values'],
                    confidence_upper=pred_data.get('upper_confidence'),
                    confidence_lower=pred_data.get('lower_confidence'),
                    status="completed"
                )
                db.add(prediction_record)
                
                # Store evaluation metrics
                metrics = results.get('metrics', {}).get(model_name, {})
                if metrics and 'error' not in metrics:
                    evaluation = ModelEvaluation(
                        stock_id=stock.id,
                        model_id=model.id,
                        eval_date=datetime.utcnow().date(),
                        mse=metrics.get('mse'),
                        mae=metrics.get('mae'),
                        rmse=metrics.get('rmse'),
                        mape=metrics.get('mape'),
                        r_squared=metrics.get('r2'),
                        directional_accuracy=metrics.get('directional_accuracy')
                    )
                    db.add(evaluation)
        
        db.commit()
        logger.info(f"✅ Prediction task completed for {ticker} in {execution_time}ms")
        
    except Exception as e:
        logger.error(f"❌ Error in prediction task: {str(e)}")
        prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
        if prediction:
            prediction.status = "failed"
            prediction.error_message = str(e)
            db.commit()
    
    finally:
        db.close()


def train_all_models():
    """
    Async task to train all models on latest data
    """
    logger.info("🔄 Starting model training task")
    
    try:
        db = SessionLocal()
        
        # Get sample stock for training
        stock = db.query(Stock).filter(Stock.ticker == 'AAPL').first()
        
        if not stock:
            logger.warning("No stocks found for training")
            return
        
        # Fetch data
        data_fetcher = DataFetcher()
        price_data = data_fetcher.fetch_yfinance('AAPL', days=365)
        
        if price_data.empty:
            logger.warning("No data available for training")
            return
        
        # Train all models
        from ml_pipeline.preprocessing import DataPreprocessor
        from ml_pipeline.feature_engineering import FeatureEngineer
        
        preprocessor = DataPreprocessor()
        feature_engineer = FeatureEngineer()
        
        df_clean = preprocessor.clean_data(price_data)
        df_features = feature_engineer.engineer_features(df_clean)
        df_normalized, _ = preprocessor.normalize_prices(df_features)
        
        X_train, y_train, X_test, y_test, _ = preprocessor.train_test_split(df_features)
        
        # Train each model
        for model in prediction_service.registry.models.values():
            try:
                if model.name == 'arima':
                    model.train(None, y_train)
                else:
                    model.train(X_train, y_train, X_val=X_test, y_val=y_test)
                
                # Update database
                db_model = db.query(Model).filter(Model.name == model.name).first()
                if db_model:
                    db_model.last_trained = datetime.utcnow()
                    db.commit()
                
            except Exception as e:
                logger.error(f"Error training {model.name}: {str(e)}")
        
        # Save models to disk
        prediction_service.registry.save_all_models()
        
        logger.info("✅ Model training completed")
        
    except Exception as e:
        logger.error(f"❌ Error in training task: {str(e)}")
    
    finally:
        db.close()
