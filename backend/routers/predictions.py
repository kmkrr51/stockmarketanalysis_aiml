"""Prediction endpoints"""

import logging
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from backend.database.db import get_db
from backend.database.models import Prediction, Stock, Model
from backend.schemas import PredictionRequest, PredictionResponse
from ml_pipeline.prediction_service import PredictionService
from ml_pipeline.data_fetcher import DataFetcher
from backend.tasks import run_prediction_task

logger = logging.getLogger(__name__)
router = APIRouter()

prediction_service = PredictionService()
data_fetcher = DataFetcher()


@router.post("/run", response_model=dict)
async def run_prediction(
    ticker: str,
    train_window: int = Query(180, ge=30, le=1000),
    forecast_horizon: int = Query(30, ge=1, le=365),
    data_years: int = Query(1, ge=1, le=5),
    exchange: str = Query("NYSE", regex="^(NYSE|NASDAQ|NSE|BSE)$"),
    models: list = Query(["linear_regression", "random_forest", "xgboost"]),
    db: Session = Depends(get_db)
):
    """
    Run predictions for a stock
    
    Args:
        ticker: Stock ticker (e.g., 'AAPL', 'INFY', 'TCS')
        train_window: Days of historical data to use for training (30-1000)
        forecast_horizon: Days to forecast ahead (1-365)
        data_years: Years of historical data to fetch (1-5, default 1)
        exchange: Stock exchange ('NYSE', 'NASDAQ', 'NSE', 'BSE')
        models: List of model names to run
    
    Returns:
        prediction_id for polling status
    """
    logger.info(f"🔄 Prediction request for {ticker} ({exchange}) with models: {models}, data_years: {data_years}")
    
    try:
        # Query with both ticker and exchange for uniqueness
        stock = db.query(Stock).filter(
            Stock.ticker == ticker.upper(),
            Stock.exchange == exchange.upper()
        ).first()
        
        if not stock:
            raise HTTPException(status_code=404, detail=f"Stock {ticker} on {exchange} not found")
        
        # Create prediction record
        prediction = Prediction(
            stock_id=stock.id,
            train_window=train_window,
            forecast_horizon=forecast_horizon,
            prediction_date=datetime.utcnow().date(),
            status="queued"
        )
        db.add(prediction)
        db.commit()
        db.refresh(prediction)
        
        # Queue async task with data_years
        try:
            run_prediction_task(
                prediction.id, ticker, train_window, forecast_horizon, models, 
                exchange=exchange, data_years=data_years
            )
        except Exception as e:
            logger.warning(f"Could not queue async task (Celery may not be running): {str(e)}")
            # Continue with sync execution
        
        logger.info(f"✅ Prediction queued - ID: {prediction.id}")
        
        return {
            "status": "queued",
            "ticker": ticker,
            "exchange": exchange,
            "prediction_id": prediction.id,
            "models": models,
            "train_window": train_window,
            "forecast_horizon": forecast_horizon,
            "data_years": data_years,
            "message": "Prediction queued for processing"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in run_prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{prediction_id}", response_model=dict)
async def get_prediction(
    prediction_id: int,
    db: Session = Depends(get_db)
):
    """Get prediction status and results"""
    try:
        prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
        
        if not prediction:
            raise HTTPException(status_code=404, detail=f"Prediction {prediction_id} not found")
        
        response = {
            "id": prediction.id,
            "status": prediction.status,
            "ticker": db.query(Stock).filter(Stock.id == prediction.stock_id).first().ticker,
            "train_window": prediction.train_window,
            "forecast_horizon": prediction.forecast_horizon,
            "execution_time_ms": prediction.execution_time_ms,
            "created_at": prediction.created_at.isoformat() if prediction.created_at else None,
            "updated_at": prediction.updated_at.isoformat() if prediction.updated_at else None
        }
        
        # Add error if present
        if prediction.error_message:
            response["error"] = prediction.error_message
        
        # Add predictions if completed
        if prediction.status == "completed" and prediction.predictions:
            response["predictions"] = prediction.predictions
            response["confidence_upper"] = prediction.confidence_upper
            response["confidence_lower"] = prediction.confidence_lower
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in get_prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=list)
async def list_predictions(
    ticker: str = Query(None),
    status: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List predictions with optional filtering"""
    query = db.query(Prediction)
    
    if ticker:
        stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
        if stock:
            query = query.filter(Prediction.stock_id == stock.id)
    
    if status:
        query = query.filter(Prediction.status == status)
    
    predictions = query.offset(skip).limit(limit).all()
    return predictions
