"""Pydantic schemas for request/response validation"""

from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field


# Stock Schemas
class StockBase(BaseModel):
    ticker: str
    exchange: str = "NYSE"  # NYSE, NASDAQ, NSE, BSE
    name: Optional[str] = None
    sector: Optional[str] = None
    market_cap: Optional[int] = None
    currency: str = "USD"
    country: Optional[str] = None


class StockCreate(StockBase):
    pass


class StockResponse(StockBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Stock Price Schemas
class StockPriceBase(BaseModel):
    date: date
    open: Decimal = Field(decimal_places=2)
    high: Decimal = Field(decimal_places=2)
    low: Decimal = Field(decimal_places=2)
    close: Decimal = Field(decimal_places=2)
    adj_close: Optional[Decimal] = None
    volume: Optional[int] = None


class StockPriceCreate(StockPriceBase):
    stock_id: int


class StockPriceResponse(StockPriceBase):
    id: int
    stock_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Technical Indicator Schemas
class TechnicalIndicatorResponse(BaseModel):
    id: int
    stock_id: int
    date: date
    sma_20: Optional[Decimal] = None
    sma_50: Optional[Decimal] = None
    sma_200: Optional[Decimal] = None
    ema_12: Optional[Decimal] = None
    ema_26: Optional[Decimal] = None
    rsi_14: Optional[Decimal] = None
    macd: Optional[Decimal] = None
    macd_signal: Optional[Decimal] = None
    macd_histogram: Optional[Decimal] = None
    bollinger_upper: Optional[Decimal] = None
    bollinger_middle: Optional[Decimal] = None
    bollinger_lower: Optional[Decimal] = None

    class Config:
        from_attributes = True


# Model Schemas
class ModelResponse(BaseModel):
    id: int
    name: str
    display_name: str
    description: Optional[str] = None
    model_type: str
    is_active: bool
    last_trained: Optional[datetime] = None

    class Config:
        from_attributes = True


# Prediction Schemas
class PredictionRequest(BaseModel):
    ticker: str
    train_window: int = Field(180, ge=30, le=1000)
    forecast_horizon: int = Field(30, ge=1, le=365)
    models: List[str] = ["linear_regression", "random_forest", "xgboost"]


class PredictionResponse(BaseModel):
    id: int
    uuid: str
    stock_id: int
    train_window: int
    forecast_horizon: int
    prediction_date: date
    predictions: Optional[List[Decimal]] = None
    confidence_upper: Optional[List[Decimal]] = None
    confidence_lower: Optional[List[Decimal]] = None
    status: str
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Evaluation Schemas
class EvaluationResponse(BaseModel):
    id: int
    stock_id: int
    model_id: int
    eval_date: date
    mse: Optional[Decimal] = None
    mae: Optional[Decimal] = None
    rmse: Optional[Decimal] = None
    mape: Optional[Decimal] = None
    r_squared: Optional[Decimal] = None
    directional_accuracy: Optional[Decimal] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Health Check Schemas
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    service: str


# Error Response Schema
class ErrorResponse(BaseModel):
    detail: str
    type: Optional[str] = None
