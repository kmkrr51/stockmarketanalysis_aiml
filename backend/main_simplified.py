"""
Simplified FastAPI Backend for Stock Market Analysis
- Serves real NSE stock data from database (25 stocks with 5-year history)
- Provides REST API for stock data, prices, and basic analytics
- No complex ML/ARIMA dependencies that cause issues
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
import os
from datetime import datetime, timedelta
import pandas as pd
from pydantic import BaseModel
from typing import List, Optional
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres123@localhost:5432/stockmarket_db'
)

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    logger.info(f"✓ Database connected: {DATABASE_URL}")
except Exception as e:
    logger.error(f"✗ Database connection failed: {e}")
    raise

# Import models
from backend.database.models import Stock, StockPrice

# FastAPI app
app = FastAPI(
    title="Stock Market Analysis API",
    description="REST API for NSE stock data and analysis",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== Pydantic Models =====

class StockResponse(BaseModel):
    id: int
    ticker: str
    name: str
    exchange: str
    sector: Optional[str] = None
    market_cap: Optional[str] = None
    currency: Optional[str] = None
    country: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True
    
    @classmethod
    def from_orm(cls, obj):
        # Convert market_cap integer to string if needed
        if hasattr(obj, 'market_cap') and isinstance(obj.market_cap, int):
            obj.market_cap = str(obj.market_cap) if obj.market_cap else None
        return super().from_orm(obj)


class PriceData(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    adj_close: float
    volume: int


class StockPriceResponse(BaseModel):
    ticker: str
    name: str
    exchange: str
    prices: List[PriceData]
    price_count: int
    date_range_start: str
    date_range_end: str


class StockStats(BaseModel):
    ticker: str
    name: str
    exchange: str
    price_count: int
    latest_price: Optional[float]
    latest_date: Optional[str]
    avg_volume: float
    price_range: dict


# ===== Health Check =====

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    try:
        session = SessionLocal()
        # Test database connection
        count = session.query(func.count(Stock.id)).scalar()
        session.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "stocks_in_db": count,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Database connection failed")


# ===== Stock Endpoints =====

@app.get("/api/stocks", tags=["Stocks"])
async def list_stocks(exchange: Optional[str] = None, sector: Optional[str] = None):
    """List all stocks or filter by exchange/sector"""
    session = SessionLocal()
    try:
        query = session.query(Stock)
        
        if exchange:
            query = query.filter(Stock.exchange == exchange.upper())
        if sector:
            query = query.filter(Stock.sector == sector)
        
        stocks = query.all()
        
        # Return as plain dicts to avoid Pydantic validation issues
        result = []
        for stock in stocks:
            result.append({
                "id": stock.id,
                "ticker": stock.ticker,
                "name": stock.name,
                "exchange": stock.exchange,
                "sector": stock.sector,
                "market_cap": str(stock.market_cap) if stock.market_cap else None,
                "currency": stock.currency,
                "country": stock.country,
                "is_active": stock.is_active,
                "created_at": stock.created_at,
                "updated_at": stock.updated_at
            })
        
        logger.info(f"Retrieved {len(result)} stocks")
        return result
    finally:
        session.close()


@app.get("/api/stocks/{ticker}", tags=["Stocks"])
async def get_stock(ticker: str, exchange: str = "NSE"):
    """Get details for a specific stock"""
    session = SessionLocal()
    try:
        stock = session.query(Stock).filter(
            Stock.ticker == ticker.upper(),
            Stock.exchange == exchange.upper()
        ).first()
        
        if not stock:
            raise HTTPException(status_code=404, detail=f"Stock {ticker}.{exchange} not found")
        
        # Return as plain dict
        return {
            "id": stock.id,
            "ticker": stock.ticker,
            "name": stock.name,
            "exchange": stock.exchange,
            "sector": stock.sector,
            "market_cap": str(stock.market_cap) if stock.market_cap else None,
            "currency": stock.currency,
            "country": stock.country,
            "is_active": stock.is_active,
            "created_at": stock.created_at,
            "updated_at": stock.updated_at
        }
    finally:
        session.close()


# ===== Price Data Endpoints =====

@app.get("/api/prices/{ticker}", response_model=StockPriceResponse, tags=["Prices"])
async def get_stock_prices(
    ticker: str,
    exchange: str = "NSE",
    days: int = Query(365, ge=1, le=1825)  # Default 1 year, max 5 years
):
    """Get historical price data for a stock"""
    session = SessionLocal()
    try:
        # Get stock
        stock = session.query(Stock).filter(
            Stock.ticker == ticker.upper(),
            Stock.exchange == exchange.upper()
        ).first()
        
        if not stock:
            raise HTTPException(status_code=404, detail=f"Stock {ticker}.{exchange} not found")
        
        # Get prices
        cutoff_date = datetime.now().date() - timedelta(days=days)
        prices = session.query(StockPrice).filter(
            StockPrice.stock_id == stock.id,
            StockPrice.date >= cutoff_date
        ).order_by(StockPrice.date).all()
        
        if not prices:
            raise HTTPException(status_code=404, detail=f"No price data found for {ticker}")
        
        # Format response
        price_list = [
            PriceData(
                date=p.date.isoformat(),
                open=p.open,
                high=p.high,
                low=p.low,
                close=p.close,
                adj_close=p.adj_close,
                volume=p.volume
            )
            for p in prices
        ]
        
        return StockPriceResponse(
            ticker=stock.ticker,
            name=stock.name,
            exchange=stock.exchange,
            prices=price_list,
            price_count=len(price_list),
            date_range_start=prices[0].date.isoformat(),
            date_range_end=prices[-1].date.isoformat()
        )
    finally:
        session.close()


# ===== Analytics Endpoints =====

@app.get("/api/stats/{ticker}", response_model=StockStats, tags=["Analytics"])
async def get_stock_stats(ticker: str, exchange: str = "NSE"):
    """Get price statistics for a stock"""
    session = SessionLocal()
    try:
        # Get stock
        stock = session.query(Stock).filter(
            Stock.ticker == ticker.upper(),
            Stock.exchange == exchange.upper()
        ).first()
        
        if not stock:
            raise HTTPException(status_code=404, detail=f"Stock {ticker}.{exchange} not found")
        
        # Get prices
        prices = session.query(StockPrice).filter(
            StockPrice.stock_id == stock.id
        ).order_by(StockPrice.date).all()
        
        if not prices:
            raise HTTPException(status_code=404, detail=f"No price data for {ticker}")
        
        # Calculate stats
        closes = [p.close for p in prices]
        volumes = [p.volume for p in prices]
        
        stats = {
            "high": max(closes),
            "low": min(closes),
            "latest": closes[-1],
            "change_percent": ((closes[-1] - closes[0]) / closes[0] * 100) if closes[0] > 0 else 0
        }
        
        return StockStats(
            ticker=stock.ticker,
            name=stock.name,
            exchange=stock.exchange,
            price_count=len(prices),
            latest_price=closes[-1],
            latest_date=prices[-1].date.isoformat(),
            avg_volume=sum(volumes) / len(volumes) if volumes else 0,
            price_range=stats
        )
    finally:
        session.close()


# ===== Metadata Endpoints =====

@app.get("/api/exchanges", tags=["Metadata"])
async def get_exchanges():
    """Get list of supported exchanges"""
    session = SessionLocal()
    try:
        exchanges = session.query(Stock.exchange).distinct().all()
        return {
            "exchanges": [e[0] for e in exchanges],
            "count": len(exchanges)
        }
    finally:
        session.close()


@app.get("/api/sectors", tags=["Metadata"])
async def get_sectors(exchange: Optional[str] = None):
    """Get list of sectors"""
    session = SessionLocal()
    try:
        query = session.query(Stock.sector).distinct()
        
        if exchange:
            query = query.filter(Stock.exchange == exchange.upper())
        
        sectors = [s[0] for s in query.all() if s[0]]
        return {
            "sectors": sectors,
            "count": len(sectors)
        }
    finally:
        session.close()


@app.get("/api/summary", tags=["Metadata"])
async def get_summary():
    """Get database summary"""
    session = SessionLocal()
    try:
        total_stocks = session.query(func.count(Stock.id)).scalar()
        nse_stocks = session.query(func.count(Stock.id)).filter(Stock.exchange == 'NSE').scalar()
        total_prices = session.query(func.count(StockPrice.id)).scalar()
        stocks_with_prices = session.query(func.count(StockPrice.stock_id.distinct())).scalar()
        
        return {
            "total_stocks": total_stocks,
            "nse_stocks": nse_stocks,
            "total_price_records": total_prices,
            "stocks_with_prices": stocks_with_prices,
            "timestamp": datetime.now().isoformat()
        }
    finally:
        session.close()


# ===== Root =====

@app.get("/", tags=["Root"])
async def root():
    """API root - returns documentation links"""
    return {
        "title": "Stock Market Analysis API",
        "version": "1.0.0",
        "description": "REST API for NSE stock data and basic analysis",
        "docs": "/docs",
        "openapi_schema": "/openapi.json",
        "endpoints": {
            "health": "/health",
            "stocks": "/api/stocks",
            "prices": "/api/prices/{ticker}",
            "stats": "/api/stats/{ticker}",
            "exchanges": "/api/exchanges",
            "sectors": "/api/sectors",
            "summary": "/api/summary"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
