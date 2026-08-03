"""Model endpoints"""

import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.database.db import get_db
from backend.database.models import Model, ModelEvaluation, Stock
from ml_pipeline.model_registry import get_model_registry
from ml_pipeline.metrics import ModelRanking

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=List[dict])
async def list_models(
    active_only: bool = Query(True),
    db: Session = Depends(get_db)
):
    """List available models"""
    logger.info("📋 Listing models")
    
    try:
        # Get models from registry
        registry = get_model_registry()
        
        # Also get from database for metadata
        query = db.query(Model)
        if active_only:
            query = query.filter(Model.is_active == True)
        
        db_models = query.all()
        
        response = []
        for model in db_models:
            registry_model = registry.get_model(model.name)
            response.append({
                "id": model.id,
                "name": model.name,
                "display_name": model.display_name,
                "description": model.description,
                "model_type": model.model_type,
                "is_active": model.is_active,
                "is_trained": registry_model.is_trained if registry_model else False,
                "last_trained": model.last_trained.isoformat() if model.last_trained else None
            })
        
        return response
    
    except Exception as e:
        logger.error(f"❌ Error listing models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/comparison", response_model=dict)
async def model_comparison(
    ticker: str = Query(...),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Compare all models for a specific stock
    Returns metrics for each model ranked by MAPE
    """
    logger.info(f"📊 Comparing models for {ticker}")
    
    try:
        stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
        if not stock:
            raise HTTPException(status_code=404, detail=f"Stock {ticker} not found")
        
        # Get evaluations from last N days
        cutoff_date = datetime.utcnow().date() - timedelta(days=days)
        
        evaluations = db.query(ModelEvaluation).filter(
            ModelEvaluation.stock_id == stock.id,
            ModelEvaluation.eval_date >= cutoff_date
        ).order_by(ModelEvaluation.eval_date.desc()).all()
        
        # Group by model (get latest evaluation for each)
        model_evals = {}
        for eval_obj in evaluations:
            if eval_obj.model_id not in model_evals:
                model_evals[eval_obj.model_id] = eval_obj
        
        # Format response
        comparison_data = []
        for model_id, eval_obj in model_evals.items():
            model = db.query(Model).filter(Model.id == model_id).first()
            if model and eval_obj.mape is not None:
                comparison_data.append({
                    "model_id": model.id,
                    "model_name": model.name,
                    "display_name": model.display_name,
                    "model_type": model.model_type,
                    "mse": float(eval_obj.mse) if eval_obj.mse else None,
                    "mae": float(eval_obj.mae) if eval_obj.mae else None,
                    "rmse": float(eval_obj.rmse) if eval_obj.rmse else None,
                    "mape": float(eval_obj.mape) if eval_obj.mape else None,
                    "r_squared": float(eval_obj.r_squared) if eval_obj.r_squared else None,
                    "directional_accuracy": float(eval_obj.directional_accuracy) if eval_obj.directional_accuracy else None,
                    "eval_date": eval_obj.eval_date.isoformat()
                })
        
        # Sort by MAPE (ascending - lower is better)
        comparison_data.sort(key=lambda x: x["mape"] if x["mape"] is not None else float('inf'))
        
        logger.info(f"✅ Comparison completed - {len(comparison_data)} models found")
        
        return {
            "ticker": ticker,
            "comparison": comparison_data,
            "best_model": comparison_data[0]["model_name"] if comparison_data else None,
            "best_mape": comparison_data[0]["mape"] if comparison_data else None,
            "timestamp": datetime.utcnow().isoformat(),
            "days_window": days
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in model_comparison: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{model_id}/metrics", response_model=dict)
async def get_model_metrics(
    model_id: int,
    ticker: str = Query(...),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get detailed metrics for a specific model and stock"""
    logger.info(f"📈 Getting metrics for model {model_id} and {ticker}")
    
    try:
        model = db.query(Model).filter(Model.id == model_id).first()
        if not model:
            raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
        
        stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
        if not stock:
            raise HTTPException(status_code=404, detail=f"Stock {ticker} not found")
        
        # Get evaluations
        cutoff_date = datetime.utcnow().date() - timedelta(days=days)
        
        evaluations = db.query(ModelEvaluation).filter(
            ModelEvaluation.stock_id == stock.id,
            ModelEvaluation.model_id == model_id,
            ModelEvaluation.eval_date >= cutoff_date
        ).order_by(ModelEvaluation.eval_date.desc()).all()
        
        if not evaluations:
            raise HTTPException(status_code=404, detail=f"No evaluations found for model {model_id}")
        
        # Format historical data
        history = []
        for eval_obj in reversed(evaluations):  # Chronological order
            history.append({
                "eval_date": eval_obj.eval_date.isoformat(),
                "mse": float(eval_obj.mse) if eval_obj.mse else None,
                "mae": float(eval_obj.mae) if eval_obj.mae else None,
                "rmse": float(eval_obj.rmse) if eval_obj.rmse else None,
                "mape": float(eval_obj.mape) if eval_obj.mape else None,
                "r_squared": float(eval_obj.r_squared) if eval_obj.r_squared else None,
                "directional_accuracy": float(eval_obj.directional_accuracy) if eval_obj.directional_accuracy else None
            })
        
        # Latest metrics
        latest = evaluations[0]
        
        return {
            "model_id": model_id,
            "model_name": model.name,
            "display_name": model.display_name,
            "ticker": ticker,
            "latest_metrics": {
                "eval_date": latest.eval_date.isoformat(),
                "mse": float(latest.mse) if latest.mse else None,
                "mae": float(latest.mae) if latest.mae else None,
                "rmse": float(latest.rmse) if latest.rmse else None,
                "mape": float(latest.mape) if latest.mape else None,
                "r_squared": float(latest.r_squared) if latest.r_squared else None,
                "directional_accuracy": float(latest.directional_accuracy) if latest.directional_accuracy else None
            },
            "history": history,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in get_model_metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
