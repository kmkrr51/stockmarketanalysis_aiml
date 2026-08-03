# Quick Start Guide - Stock Market Analysis API

## 🚀 Access Your Backend

**API URL**: [http://localhost:8000](http://localhost:8000)  
**API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)  
**Alternative Docs**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## ✅ Service Status

| Service | URL | Status |
|---------|-----|--------|
| FastAPI | http://localhost:8000 | ✅ Running |
| PostgreSQL | localhost:5432 | ✅ Running |
| Redis | localhost:6379 | ✅ Running |

## 📊 Database Summary

- **Total Stocks**: 245 (235 NSE + 10 NYSE)
- **Stocks with Data**: 25 NSE stocks with complete 5-year history
- **Price Records**: 31,250 (1,250 per stock × 25 stocks)
- **Time Period**: 2021-2026 (5 years)

## 🧪 Quick API Tests

### 1. Health Check
```bash
# Python
python -c "import requests; print(requests.get('http://localhost:8000/health').json())"

# PowerShell
(Invoke-WebRequest -Uri http://localhost:8000/health).Content | ConvertFrom-Json | ConvertTo-Json
```

### 2. List All NSE Stocks
```bash
python -c "import requests; stocks = requests.get('http://localhost:8000/api/stocks?exchange=NSE').json(); print(f'NSE Stocks: {len(stocks)}'); print([s['ticker'] for s in stocks[:10]])"
```

### 3. Get Specific Stock Info
```bash
python -c "import requests; stock = requests.get('http://localhost:8000/api/stocks/INFY?exchange=NSE').json(); print(f'{stock[\"ticker\"]}: {stock[\"name\"]} | Sector: {stock[\"sector\"]}')"
```

### 4. Get Price Data (Last 30 Days)
```bash
python -c "
import requests
prices = requests.get('http://localhost:8000/api/prices/INFY?exchange=NSE&days=30').json()
print(f'Ticker: {prices[\"ticker\"]}')
print(f'Records: {prices[\"price_count\"]}')
print(f'Date Range: {prices[\"date_range_start\"]} to {prices[\"date_range_end\"]}')
print('Latest 3 prices:')
for p in prices['prices'][-3:]:
    print(f\"  {p['date']}: Close={p['close']:.2f}\")
"
```

### 5. Get Stock Statistics
```bash
python -c "
import requests
stats = requests.get('http://localhost:8000/api/stats/INFY?exchange=NSE').json()
print(f'{stats[\"ticker\"]}: {stats[\"name\"]}')
print(f'Latest: ₹{stats[\"latest_price\"]:.2f} ({stats[\"latest_date\"]})')
print(f'Range: ₹{stats[\"price_range\"][\"low\"]:.2f} - ₹{stats[\"price_range\"][\"high\"]:.2f}')
print(f'5Y Change: {stats[\"price_range\"][\"change_percent\"]:.2f}%')
print(f'Records: {stats[\"price_count\"]}')
"
```

### 6. Run Full API Test Suite
```bash
python test_api.py
```

## 📈 API Endpoints Reference

### Stock Information
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/stocks` | GET | List all stocks (with filters) |
| `/api/stocks/{ticker}` | GET | Get specific stock details |
| `/api/exchanges` | GET | List supported exchanges |
| `/api/sectors` | GET | List all sectors |

### Price Data
| Endpoint | Method | Description |
| `/api/prices/{ticker}` | GET | Historical price data (OHLCV) |

### Analytics
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/stats/{ticker}` | GET | Stock statistics & trends |
| `/api/summary` | GET | Database overview |

### System
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check & DB status |
| `/docs` | GET | Swagger UI (interactive) |
| `/redoc` | GET | ReDoc (alternative docs) |
| `/openapi.json` | GET | OpenAPI 3.0 schema |

## 🔍 Example Queries

### Get All IT Services Stocks
```bash
curl "http://localhost:8000/api/stocks?sector=IT%20Services" | python -m json.tool
```

### Get INFY 5-Year History
```bash
curl "http://localhost:8000/api/prices/INFY?days=1825" | python -m json.tool
```

### Compare Multiple Stocks
```bash
python -c "
import requests
tickers = ['INFY', 'TCS', 'WIPRO']
for ticker in tickers:
    stats = requests.get(f'http://localhost:8000/api/stats/{ticker}?exchange=NSE').json()
    print(f'{ticker}: ₹{stats[\"latest_price\"]:.2f} ({stats[\"price_range\"][\"change_percent\"]:.1f}% YTD)')
"
```

## 📥 Database Exports

Need to backup or export data?

```bash
# PostgreSQL dump (manual)
docker exec stock_prediction_postgres pg_dump -U postgres stockmarket_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore from backup
docker exec -i stock_prediction_postgres psql -U postgres stockmarket_db < backup.sql
```

## 🔧 Control Services

### Start Backend
```bash
cd d:\workspace\stockmarketanalysis_aiml
python -m uvicorn backend.main_simplified:app --host 0.0.0.0 --port 8000
```

### Start All Services (Docker)
```bash
cd d:\workspace\stockmarketanalysis_aiml
docker-compose up postgres redis -d
```

### Check Docker Status
```bash
docker-compose ps
```

### View Logs
```bash
docker logs stock_prediction_postgres
docker logs stock_prediction_redis
```

## 🎯 25 Working Stocks by Category

**IT Services**: INFY, TCS, WIPRO, HCLTECH, TECHM, MPHASIS  
**Banking**: SBIN, ICICIBANK, HDFC, AXISBANK, KOTAKBANK  
**Energy**: RELIANCE, NTPC, POWERGRID  
**FMCG**: ITC, NESTLEIND, BRITANNIA  
**Pharma**: SUNPHARMA, DRREDDY, CIPLA  
**Metals**: TATASTEEL, JSWSTEEL, HINDALCO  
**Other**: MARUTI, LT  

## 📚 Documentation Files

- `DEPLOYMENT_SUMMARY.md` - Full deployment details
- `backend/main_simplified.py` - API source code
- `backend/database/models.py` - Database schema
- `test_api.py` - API test script
- `.env` - Configuration (PostgreSQL, Redis)
- `requirements.txt` - Dependencies

## 🆘 Common Issues

### Port Already in Use
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Database Connection Failed
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart if needed
docker-compose up postgres -d
```

### API Returns 500 Error
```bash
# Check backend logs
tail -100 backend_logs.txt  # or check terminal where uvicorn runs
```

## 📝 Notes

- All endpoints support CORS (cross-origin requests)
- API documentation auto-generated by FastAPI
- Database runs in PostgreSQL container (persistent volume)
- Redis cache for potential future use
- No ML/predictions in current version (dependency management)

## 🚀 Next Steps

1. ✅ **Deploy More Stocks**: Upgrade data source to Alpha Vantage ($29/mo)
2. ⬜ **Build Dashboard**: React frontend connected to this API
3. ⬜ **Add Predictions**: Simple technical analysis models using 25 stocks
4. ⬜ **Scale to Cloud**: Docker → AWS/Azure deployment

---

**Backend Status**: ✅ **LIVE & READY FOR USE**

Questions? Check `DEPLOYMENT_SUMMARY.md` or API `/docs` endpoint.
