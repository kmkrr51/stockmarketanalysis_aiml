"""Stock data endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from backend.database.db import get_db
from backend.database.models import Stock, StockPrice
from backend.schemas import StockResponse, StockPriceResponse

router = APIRouter()


@router.get("", response_model=List[StockResponse])
async def list_stocks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all stocks"""
    stocks = db.query(Stock).offset(skip).limit(limit).all()
    return stocks


@router.get("/{ticker}", response_model=StockResponse)
async def get_stock(
    ticker: str,
    db: Session = Depends(get_db)
):
    """Get stock by ticker"""
    stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
    if not stock:
        return {"error": f"Stock {ticker} not found"}
    return stock


@router.get("/{ticker}/prices", response_model=List[StockPriceResponse])
async def get_stock_prices(
    ticker: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get recent prices for a stock"""
    stock = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
    if not stock:
        return {"error": f"Stock {ticker} not found"}
    
    prices = db.query(StockPrice).filter(
        StockPrice.stock_id == stock.id
    ).order_by(StockPrice.date.desc()).limit(days).all()
    
    # Reverse to get chronological order
    return list(reversed(prices))


@router.post("", response_model=StockResponse)
async def create_stock(
    ticker: str,
    name: str = None,
    sector: str = None,
    market_cap: int = None,
    db: Session = Depends(get_db)
):
    """Create a new stock"""
    # Check if exists
    existing = db.query(Stock).filter(Stock.ticker == ticker.upper()).first()
    if existing:
        return {"error": f"Stock {ticker} already exists"}
    
    stock = Stock(
        ticker=ticker.upper(),
        name=name,
        sector=sector,
        market_cap=market_cap
    )
    db.add(stock)
    db.commit()
    db.refresh(stock)
    return stock
