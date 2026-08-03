"""Stock data endpoints"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from backend.database.db import get_db
from backend.database.models import Stock, StockPrice
from backend.schemas import StockResponse, StockPriceResponse
from ml_pipeline.data_fetcher import DataFetcher

router = APIRouter()
data_fetcher = DataFetcher()


@router.get("", response_model=List[StockResponse])
async def list_stocks(
    exchange: str = Query(None, regex="^(NYSE|NASDAQ|NSE|BSE|All)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all stocks, optionally filtered by exchange"""
    query = db.query(Stock)
    
    if exchange and exchange != "All":
        query = query.filter(Stock.exchange == exchange.upper())
    
    stocks = query.offset(skip).limit(limit).all()
    return stocks


@router.get("/exchange/{exchange}", response_model=List[StockResponse])
async def list_stocks_by_exchange(
    exchange: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List stocks by specific exchange"""
    stocks = db.query(Stock).filter(
        Stock.exchange == exchange.upper()
    ).offset(skip).limit(limit).all()
    
    if not stocks:
        return {"message": f"No stocks found on {exchange}"}
    
    return stocks


@router.get("/{ticker}", response_model=StockResponse)
async def get_stock(
    ticker: str,
    exchange: str = Query("NYSE", regex="^(NYSE|NASDAQ|NSE|BSE)$"),
    db: Session = Depends(get_db)
):
    """Get stock by ticker and exchange"""
    stock = db.query(Stock).filter(
        Stock.ticker == ticker.upper(),
        Stock.exchange == exchange.upper()
    ).first()
    
    if not stock:
        raise HTTPException(
            status_code=404,
            detail=f"Stock {ticker} on {exchange} not found"
        )
    
    return stock


@router.get("/{ticker}/prices", response_model=List[StockPriceResponse])
async def get_stock_prices(
    ticker: str,
    exchange: str = Query("NYSE", regex="^(NYSE|NASDAQ|NSE|BSE)$"),
    days: int = Query(30, ge=1, le=1825),  # Up to 5 years
    db: Session = Depends(get_db)
):
    """Get recent prices for a stock (up to 5 years of daily data)"""
    stock = db.query(Stock).filter(
        Stock.ticker == ticker.upper(),
        Stock.exchange == exchange.upper()
    ).first()
    
    if not stock:
        raise HTTPException(
            status_code=404,
            detail=f"Stock {ticker} on {exchange} not found"
        )
    
    prices = db.query(StockPrice).filter(
        StockPrice.stock_id == stock.id
    ).order_by(StockPrice.date.desc()).limit(days).all()
    
    # Reverse to get chronological order
    return list(reversed(prices))


@router.post("", response_model=StockResponse)
async def create_stock(
    ticker: str,
    exchange: str = Query("NYSE", regex="^(NYSE|NASDAQ|NSE|BSE)$"),
    name: str = None,
    sector: str = None,
    country: str = None,
    market_cap: int = None,
    db: Session = Depends(get_db)
):
    """Create a new stock"""
    ticker_upper = ticker.upper()
    exchange_upper = exchange.upper()
    
    # Check if exists
    existing = db.query(Stock).filter(
        Stock.ticker == ticker_upper,
        Stock.exchange == exchange_upper
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Stock {ticker} on {exchange} already exists"
        )
    
    stock = Stock(
        ticker=ticker_upper,
        exchange=exchange_upper,
        name=name,
        sector=sector,
        country=country,
        market_cap=market_cap,
        currency="INR" if exchange_upper in ["NSE", "BSE"] else "USD"
    )
    db.add(stock)
    db.commit()
    db.refresh(stock)
    
    return stock


# NSE-Specific Endpoints
@router.post("/nse/add", response_model=StockResponse)
async def add_nse_stock(
    ticker: str,
    name: str = None,
    sector: str = None,
    market_cap: int = None,
    db: Session = Depends(get_db)
):
    """
    Add NSE (National Stock Exchange of India) stock
    Automatically appends .NS suffix and sets currency to INR
    
    Example: ticker='INFY' becomes 'INFY' with exchange='NSE'
    """
    return await create_stock(
        ticker=ticker,
        exchange="NSE",
        name=name,
        sector=sector,
        country="India",
        market_cap=market_cap,
        db=db
    )


@router.post("/bse/add", response_model=StockResponse)
async def add_bse_stock(
    ticker: str,
    name: str = None,
    sector: str = None,
    market_cap: int = None,
    db: Session = Depends(get_db)
):
    """
    Add BSE (Bombay Stock Exchange) stock
    Automatically sets exchange='BSE' and currency to INR
    """
    return await create_stock(
        ticker=ticker,
        exchange="BSE",
        name=name,
        sector=sector,
        country="India",
        market_cap=market_cap,
        db=db
    )


@router.post("/nse/bulk-add", response_model=dict)
async def add_bulk_nse_stocks(
    tickers: List[str] = Query(...),
    db: Session = Depends(get_db)
):
    """
    Add multiple NSE stocks at once
    
    Example: /stocks/nse/bulk-add?tickers=INFY&tickers=TCS&tickers=WIPRO
    """
    created = []
    skipped = []
    errors = []
    
    for ticker in tickers:
        try:
            existing = db.query(Stock).filter(
                Stock.ticker == ticker.upper(),
                Stock.exchange == "NSE"
            ).first()
            
            if existing:
                skipped.append(ticker)
            else:
                stock = Stock(
                    ticker=ticker.upper(),
                    exchange="NSE",
                    name=ticker,
                    country="India",
                    currency="INR"
                )
                db.add(stock)
                db.commit()
                db.refresh(stock)
                created.append({"ticker": ticker, "id": stock.id})
        except Exception as e:
            errors.append({"ticker": ticker, "error": str(e)})
    
    return {
        "created": created,
        "skipped": skipped,
        "errors": errors,
        "summary": {
            "total_requested": len(tickers),
            "created": len(created),
            "skipped": len(skipped),
            "failed": len(errors)
        }
    }


@router.get("/nse/list", response_model=List[StockResponse])
async def list_nse_stocks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """List all NSE stocks"""
    stocks = db.query(Stock).filter(
        Stock.exchange == "NSE"
    ).offset(skip).limit(limit).all()
    
    return stocks
