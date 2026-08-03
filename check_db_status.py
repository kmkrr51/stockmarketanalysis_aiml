#!/usr/bin/env python3
"""Check database status without modification"""

from sqlalchemy import create_engine, func, text
from sqlalchemy.orm import sessionmaker
from backend.database.models import Stock, StockPrice

engine = create_engine('postgresql://postgres:postgres123@localhost:5432/stockmarket_db')
Session = sessionmaker(bind=engine)
session = Session()

try:
    total_stocks = session.query(func.count(Stock.id)).scalar()
    nse_stocks = session.query(func.count(Stock.id)).filter(Stock.exchange == 'NSE').scalar()
    stocks_with_prices = session.query(func.count(StockPrice.stock_id.distinct())).scalar()
    total_prices = session.query(func.count(StockPrice.id)).scalar()

    print(f'Total Stocks: {total_stocks}')
    print(f'NSE Stocks: {nse_stocks}')
    print(f'Stocks with Prices: {stocks_with_prices}')
    print(f'Total Price Records: {total_prices}')
    print()

    # Show stocks WITH prices
    stocks_with_data = session.query(Stock.ticker, func.count(StockPrice.id).label('count')).join(StockPrice).group_by(Stock.id).all()
    print(f'Stocks with Price Data ({len(stocks_with_data)}):')
    for ticker, count in sorted(stocks_with_data):
        print(f'  {ticker}: {count} records')
        
finally:
    session.close()
