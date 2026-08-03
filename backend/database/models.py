"""SQLAlchemy database models for Stock Market Prediction Platform"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, TIMESTAMP, BigInteger, Numeric, Date, JSON, ARRAY, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid

Base = declarative_base()


class Stock(Base):
    """Stock entity - represents a ticker/stock"""
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), nullable=False, index=True)  # Increased to support .NS/.BO suffixes
    exchange = Column(String(20), nullable=False, default="NYSE", index=True)  # NYSE, NASDAQ, NSE, BSE
    name = Column(String(255), nullable=True)
    sector = Column(String(100), nullable=True)
    market_cap = Column(BigInteger, nullable=True)
    currency = Column(String(10), default="USD")
    country = Column(String(50), nullable=True)  # USA, India, etc.
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint: ticker + exchange combination
    __table_args__ = (
        UniqueConstraint('ticker', 'exchange', name='uq_ticker_exchange'),
        Index('idx_stocks_ticker_exchange', 'ticker', 'exchange'),
    )

    # Relationships
    prices = relationship("StockPrice", back_populates="stock", cascade="all, delete-orphan")
    indicators = relationship("TechnicalIndicator", back_populates="stock", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="stock", cascade="all, delete-orphan")
    evaluations = relationship("ModelEvaluation", back_populates="stock", cascade="all, delete-orphan")


class StockPrice(Base):
    """Daily stock price data (OHLCV)"""
    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    open = Column(Numeric(10, 2), nullable=False)
    high = Column(Numeric(10, 2), nullable=False)
    low = Column(Numeric(10, 2), nullable=False)
    close = Column(Numeric(10, 2), nullable=False)
    adj_close = Column(Numeric(10, 2), nullable=True)
    volume = Column(BigInteger, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="prices")

    __table_args__ = (
        UniqueConstraint('stock_id', 'date', name='uq_stock_date'),
        Index('idx_stock_prices_stock_date', 'stock_id', 'date'),
        Index('idx_stock_prices_date', 'date'),
    )


class TechnicalIndicator(Base):
    """Technical indicators calculated from price data"""
    __tablename__ = "technical_indicators"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    
    # Moving averages
    sma_20 = Column(Numeric(10, 2), nullable=True)
    sma_50 = Column(Numeric(10, 2), nullable=True)
    sma_200 = Column(Numeric(10, 2), nullable=True)
    ema_12 = Column(Numeric(10, 2), nullable=True)
    ema_26 = Column(Numeric(10, 2), nullable=True)
    
    # Momentum indicators
    rsi_14 = Column(Numeric(5, 2), nullable=True)
    macd = Column(Numeric(10, 4), nullable=True)
    macd_signal = Column(Numeric(10, 4), nullable=True)
    macd_histogram = Column(Numeric(10, 4), nullable=True)
    
    # Volatility indicators
    bollinger_upper = Column(Numeric(10, 2), nullable=True)
    bollinger_middle = Column(Numeric(10, 2), nullable=True)
    bollinger_lower = Column(Numeric(10, 2), nullable=True)
    atr = Column(Numeric(10, 4), nullable=True)
    
    # Volume indicators
    obv = Column(BigInteger, nullable=True)
    
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="indicators")

    __table_args__ = (
        UniqueConstraint('stock_id', 'date', name='uq_indicators_stock_date'),
        Index('idx_technical_indicators_stock_date', 'stock_id', 'date'),
    )


class Model(Base):
    """ML model metadata"""
    __tablename__ = "models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    display_name = Column(String(255), nullable=True)
    description = Column(String(500), nullable=True)
    model_type = Column(String(50), nullable=False)  # regression, ensemble, timeseries, neural_network
    hyperparams = Column(JSONB, nullable=True)
    last_trained = Column(TIMESTAMP, nullable=True)
    train_size = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    predictions = relationship("Prediction", back_populates="model")
    evaluations = relationship("ModelEvaluation", back_populates="model")


class Prediction(Base):
    """Prediction results from models"""
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    model_id = Column(Integer, ForeignKey("models.id", ondelete="SET NULL"), nullable=True, index=True)
    
    train_window = Column(Integer, nullable=False)  # days used for training
    forecast_horizon = Column(Integer, nullable=False)  # days to forecast
    prediction_date = Column(Date, nullable=False)  # date when prediction was made
    
    predictions = Column(ARRAY(Numeric(10, 2)), nullable=True)  # predicted prices
    confidence_upper = Column(ARRAY(Numeric(10, 2)), nullable=True)  # upper confidence interval
    confidence_lower = Column(ARRAY(Numeric(10, 2)), nullable=True)  # lower confidence interval
    
    status = Column(String(20), default="pending")  # pending, completed, failed
    error_message = Column(String(500), nullable=True)
    execution_time_ms = Column(Integer, nullable=True)  # time to compute prediction
    
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="predictions")
    model = relationship("Model", back_populates="predictions")

    __table_args__ = (
        Index('idx_predictions_status', 'status'),
    )


class ModelEvaluation(Base):
    """Evaluation metrics for models on specific stocks"""
    __tablename__ = "model_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False, index=True)
    model_id = Column(Integer, ForeignKey("models.id", ondelete="CASCADE"), nullable=False, index=True)
    eval_date = Column(Date, nullable=False, index=True)
    
    # Metrics
    mse = Column(Numeric(12, 6), nullable=True)  # Mean Squared Error
    mae = Column(Numeric(12, 6), nullable=True)  # Mean Absolute Error
    rmse = Column(Numeric(12, 6), nullable=True)  # Root Mean Squared Error
    mape = Column(Numeric(12, 6), nullable=True)  # Mean Absolute Percentage Error
    r_squared = Column(Numeric(5, 4), nullable=True)  # Coefficient of Determination
    directional_accuracy = Column(Numeric(5, 2), nullable=True)  # % correct direction predictions
    
    sample_count = Column(Integer, nullable=True)  # number of samples evaluated
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="evaluations")
    model = relationship("Model", back_populates="evaluations")

    __table_args__ = (
        UniqueConstraint('stock_id', 'model_id', 'eval_date', name='uq_eval_stock_model_date'),
    )


class User(Base):
    """User accounts for authentication"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuditLog(Base):
    """Audit trail for API actions"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(255), nullable=False)
    resource = Column(String(255), nullable=False)
    details = Column(JSONB, nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
