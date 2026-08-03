# Developer Quick-Start Guide

**Version:** 1.0  
**Last Updated:** 2026-08-03

> 🚀 Get up and running with the Stock Market Prediction Platform in 15 minutes!

---

## 1. Project Overview

**What is this project?**
A full-stack AI application that predicts stock prices using multiple machine learning models (Linear Regression, Random Forest, ARIMA, XGBoost, LSTM) and allows users to compare model accuracy.

**Tech Stack:**
- **Frontend:** React.js (Vite, TypeScript, Redux, Recharts)
- **Backend:** Python/FastAPI, PostgreSQL, Redis
- **ML:** TensorFlow, Scikit-Learn, XGBoost, Statsmodels
- **DevOps:** Docker, Docker Compose, GitHub Actions, Kubernetes

**Key Features:**
- ✅ Real-time stock price predictions
- ✅ Multi-model comparison with accuracy metrics
- ✅ Interactive charts and visualizations
- ✅ Asynchronous prediction processing
- ✅ Caching for performance
- ✅ RESTful API + WebSocket support

---

## 2. Project Structure

```
stockmarketanalysis_aiml/
├── frontend/                 # React.js SPA
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── store/           # Redux store
│   │   ├── services/        # API clients
│   │   └── types/           # TypeScript types
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                  # Python FastAPI server
│   ├── app/
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # Business logic
│   │   ├── models/          # Database & schemas
│   │   └── ml/              # ML pipeline
│   ├── requirements.txt
│   └── main.py
│
├── kubernetes/              # K8s manifests
├── docker-compose.yml       # Local dev environment
├── .github/workflows/       # CI/CD pipelines
│
├── brd.md                   # Business requirements
├── HLD.md                   # High-level design (THIS IS YOUR MAIN REFERENCE!)
├── TECH_SPEC.md            # Technical specifications
├── ARCHITECTURE_ROADMAP.md # Architecture & roadmap
└── README.md               # Project readme
```

---

## 3. Setup Instructions

### 3.1 Prerequisites

```bash
# Install required software
# Node.js 18+
# Python 3.10+
# Docker & Docker Compose
# PostgreSQL 13+
# Redis 7.0+

# Verify installations
node --version    # v18+
python --version  # 3.10+
docker --version  # 20+
```

### 3.2 Clone & Initial Setup

```bash
# Clone repository
git clone <repo-url>
cd stockmarketanalysis_aiml

# Copy environment files
cp .env.example .env
```

### 3.3 Backend Setup (Python)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables (edit .env file)
ENVIRONMENT=development
DATABASE_URL=postgresql://stock_user:stock_password@localhost:5432/stock_prediction
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
```

### 3.4 Frontend Setup (React)

```bash
# In new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env file
echo "REACT_APP_API_URL=http://localhost:8000" > .env

# Verify setup
npm run lint
```

### 3.5 Docker Compose (Recommended for Dev)

```bash
# Start all services (database, redis, backend, frontend)
docker-compose up -d

# Verify services
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down
```

---

## 4. Running the Application

### Option 1: Docker Compose (Easiest)

```bash
# Start everything
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# Terminal 1: Start backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload

# Terminal 2: Start frontend
cd frontend
npm run dev

# Terminal 3 (optional): Start Celery worker
cd backend
celery -A app.tasks worker --loglevel=info

# Access the application
# Frontend: http://localhost:5173 (Vite default)
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## 5. Key API Endpoints

### Stock Data

```bash
# Get list of available stocks
curl http://localhost:8000/api/stocks/list

# Get historical data for AAPL (last 1 month)
curl "http://localhost:8000/api/stocks/AAPL/historical?start_date=2024-07-01&end_date=2024-08-01"

# Get technical indicators
curl "http://localhost:8000/api/stocks/AAPL/indicators?window=20"
```

### Predictions

```bash
# Run prediction (async)
curl -X POST http://localhost:8000/api/predictions/run \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "train_window_days": 180,
    "forecast_horizon_days": 30,
    "models": ["linear_regression", "random_forest", "lstm"],
    "include_confidence_intervals": true
  }'

# Response:
# {
#   "success": true,
#   "data": {
#     "prediction_id": "550e8400-e29b-41d4-a716-446655440000",
#     "status": "queued"
#   }
# }

# Poll for results
curl http://localhost:8000/api/predictions/550e8400-e29b-41d4-a716-446655440000

# View API documentation
# Open: http://localhost:8000/docs
```

### Models

```bash
# Get available models
curl http://localhost:8000/api/models/available

# Compare model performance
curl "http://localhost:8000/api/models/comparison?ticker=AAPL&date_range_days=30"

# Response includes:
# {
#   "ticker": "AAPL",
#   "models": {
#     "linear_regression": {"mse": 2.5, "mae": 1.2, "mape": 0.89, "r_squared": 0.92},
#     "random_forest": {"mse": 2.0, "mae": 1.0, "mape": 0.75, "r_squared": 0.95},
#     ...
#   },
#   "best_model": "random_forest"
# }
```

---

## 6. Common Development Tasks

### 6.1 Running Tests

```bash
# Backend tests
cd backend
pytest                    # Run all tests
pytest -v                 # Verbose output
pytest --cov              # With coverage
pytest tests/unit/        # Run only unit tests

# Frontend tests
cd frontend
npm test                  # Run vitest
npm run test:coverage     # With coverage
```

### 6.2 Database Management

```bash
# Create database tables
cd backend
python -c "from app.database import init_db; init_db()"

# View database
# Using psql:
psql -U stock_user -d stock_prediction

# Useful queries:
# \dt                    # List tables
# SELECT * FROM stocks;  # View data
# \q                     # Exit
```

### 6.3 Running ML Training

```bash
# Train all models for a ticker
cd backend
python -c "
from app.ml.training import ModelTrainer
trainer = ModelTrainer('AAPL', train_window_days=180)
results = trainer.train_all_models()
print(results)
"

# Or trigger via API
curl -X POST http://localhost:8000/api/models/linear_regression/retrain \
  -H "Content-Type: application/json" \
  -d '{"start_date": "2023-01-01", "end_date": "2024-08-01"}'
```

### 6.4 Checking Logs

```bash
# Backend logs
docker-compose logs -f backend

# Frontend logs
docker-compose logs -f frontend

# Celery worker logs
docker-compose logs -f celery_worker

# Follow logs in real-time
docker-compose logs -f --tail=100
```

### 6.5 Cache Management

```bash
# Connect to Redis CLI
redis-cli

# Useful commands:
# PING                           # Check connection
# KEYS *                         # List all keys
# GET stock_prices:AAPL          # Get specific key
# DEL <key>                      # Delete key
# FLUSHDB                        # Clear all keys
# EXIT                           # Quit Redis CLI
```

---

## 7. Frontend Development Guide

### 7.1 Adding a New Component

```tsx
// src/components/MyComponent.tsx
import React from 'react'
import { Button } from 'shadcn-ui/button'

interface MyComponentProps {
  title: string
  onAction?: () => void
}

export const MyComponent: React.FC<MyComponentProps> = ({ 
  title, 
  onAction 
}) => {
  return (
    <div className="p-4 border rounded-lg">
      <h2 className="text-lg font-bold">{title}</h2>
      <Button onClick={onAction}>Click Me</Button>
    </div>
  )
}
```

### 7.2 Using Redux Store

```tsx
// src/pages/MyPage.tsx
import { useDispatch, useSelector } from 'react-redux'
import { RootState } from '../store'
import { runPrediction } from '../store/slices/predictionSlice'

export const MyPage = () => {
  const dispatch = useDispatch()
  const { predictions, loading } = useSelector((state: RootState) => state.predictions)

  const handlePredict = () => {
    dispatch(runPrediction({
      ticker: 'AAPL',
      models: ['random_forest']
    }))
  }

  return (
    <div>
      <button onClick={handlePredict} disabled={loading}>
        {loading ? 'Loading...' : 'Run Prediction'}
      </button>
      {predictions && <pre>{JSON.stringify(predictions, null, 2)}</pre>}
    </div>
  )
}
```

### 7.3 Calling Backend API

```tsx
// src/services/stockService.ts
import axios from 'axios'

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000'

export const stockService = {
  getHistoricalData: (ticker: string, startDate: string, endDate: string) =>
    axios.get(`${API_URL}/api/stocks/${ticker}/historical`, {
      params: { start_date: startDate, end_date: endDate }
    }),

  getIndicators: (ticker: string, window: number = 20) =>
    axios.get(`${API_URL}/api/stocks/${ticker}/indicators`, {
      params: { window }
    })
}

// Usage in component:
import { useQuery } from '@tanstack/react-query'
import { stockService } from '../services/stockService'

export const StockChart = ({ ticker }: { ticker: string }) => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['stockData', ticker],
    queryFn: () => stockService.getHistoricalData(ticker, '2024-01-01', '2024-08-01')
  })

  if (isLoading) return <div>Loading...</div>
  if (error) return <div>Error loading data</div>

  return <pre>{JSON.stringify(data, null, 2)}</pre>
}
```

---

## 8. Backend Development Guide

### 8.1 Creating a New API Endpoint

```python
# app/routes/my_routes.py
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()

class MyRequest(BaseModel):
    ticker: str
    days: int = 30

@router.post("/my-endpoint")
async def my_endpoint(request: MyRequest):
    """
    Description of what this endpoint does.
    
    Args:
        request: MyRequest object
    
    Returns:
        dict: Result data
    """
    if not request.ticker:
        raise HTTPException(status_code=400, detail="Ticker required")
    
    # Your business logic here
    result = {"ticker": request.ticker, "processed": True}
    
    return {
        "success": True,
        "data": result
    }

# Register in main.py:
# app.include_router(my_routes.router, prefix="/api/my", tags=["MyEndpoint"])
```

### 8.2 Working with Database

```python
# Example: Query stock data
from sqlalchemy.orm import Session
from app.models.database import Stock, StockPrice

def get_stock_data(db: Session, ticker: str):
    stock = db.query(Stock).filter(Stock.ticker == ticker).first()
    if not stock:
        return None
    
    prices = db.query(StockPrice).filter(
        StockPrice.stock_id == stock.id
    ).order_by(StockPrice.date.desc()).limit(30).all()
    
    return {
        "ticker": stock.ticker,
        "name": stock.name,
        "prices": [
            {
                "date": p.date.isoformat(),
                "close": float(p.close),
                "volume": p.volume
            }
            for p in prices
        ]
    }
```

### 8.3 ML Model Inference

```python
# app/services/ml_service.py
from app.ml.prediction import PredictionEngine

class MLService:
    def __init__(self):
        # Models loaded at startup (in app lifespan)
        self.models = {}  # Pre-loaded models
    
    async def predict(self, ticker: str, models: List[str], horizon: int):
        """Run predictions using specified models"""
        engine = PredictionEngine(ticker, {
            name: self.models[name] for name in models if name in self.models
        })
        
        predictions = engine.predict_multiple_models(forecast_horizon=horizon)
        
        return predictions

# Usage in endpoint:
@router.post("/predictions/run")
async def run_prediction(request: PredictionRequest):
    ml_service = MLService()
    predictions = await ml_service.predict(
        ticker=request.ticker,
        models=request.models,
        horizon=request.forecast_horizon_days
    )
    return predictions
```

---

## 9. Debugging Tips

### 9.1 Frontend Debugging

```javascript
// Browser DevTools
// 1. Open DevTools: F12
// 2. Console tab: Check for JS errors
// 3. Network tab: Check API calls
// 4. Redux DevTools extension: Inspect state changes

// Useful console commands:
console.log('Debug message')
console.table(dataArray)  // Print as table
debugger;                 // Breakpoint
```

### 9.2 Backend Debugging

```python
# Using print statements
print(f"DEBUG: ticker={ticker}, window={window}")

# Using logging
import logging
logger = logging.getLogger(__name__)
logger.info("Starting prediction")
logger.error(f"Error: {str(e)}")

# Using debugger (pdb)
import pdb
pdb.set_trace()  # Stops execution here

# Or use debugger in IDE (PyCharm, VS Code)
# Set breakpoints, step through code
```

### 9.3 Database Debugging

```bash
# Connect to PostgreSQL
psql -U stock_user -d stock_prediction

# Useful commands:
\dt                              # List tables
\d+ stocks                       # Describe table structure
SELECT COUNT(*) FROM stock_prices;  # Count rows
EXPLAIN ANALYZE SELECT * FROM stock_prices;  # Show query plan
```

---

## 10. Common Issues & Solutions

### Issue: "Cannot connect to PostgreSQL"

```bash
# Solution 1: Check if PostgreSQL is running
docker ps | grep postgres

# Solution 2: Check connection string
echo $DATABASE_URL

# Solution 3: Verify credentials
docker-compose exec postgres psql -U stock_user -d stock_prediction
```

### Issue: "Models not found / ML inference failing"

```bash
# Solution 1: Check if models are trained
ls -la app/ml/models/

# Solution 2: Train models
cd backend
python -m app.ml.training

# Solution 3: Check model path in code
# Ensure path is correct in app/ml/prediction.py
```

### Issue: "Frontend not connecting to backend"

```bash
# Solution 1: Check CORS is enabled
# In backend/app/main.py:
# app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"])

# Solution 2: Check API URL in frontend
echo $REACT_APP_API_URL

# Solution 3: Test API directly
curl http://localhost:8000/api/health
```

### Issue: "Redis connection refused"

```bash
# Solution 1: Check if Redis is running
docker ps | grep redis

# Solution 2: Check connection string
echo $REDIS_URL

# Solution 3: Restart Redis
docker-compose restart redis
```

---

## 11. Performance Tips

```python
# 1. Use caching for frequently accessed data
@router.get("/api/stocks/list")
@cache_result(ttl=3600)  # Cache for 1 hour
async def get_stock_list():
    pass

# 2. Use async/await for I/O operations
async def fetch_data():
    # Faster for I/O operations
    pass

# 3. Use database indexes
# In PostgreSQL:
CREATE INDEX idx_stock_prices_date ON stock_prices(stock_id, date DESC);

# 4. Batch database queries
# Instead of N queries in a loop:
stocks = db.query(Stock).filter(Stock.ticker.in_(ticker_list)).all()

# 5. Pre-load models at startup
# In app/main.py lifespan:
@asynccontextmanager
async def lifespan(app):
    # Load models once
    models = load_all_models()
    app.state.models = models
    yield
```

---

## 12. Useful Commands Cheatsheet

```bash
# Docker Compose
docker-compose up -d              # Start all services
docker-compose down               # Stop all services
docker-compose logs -f backend    # View backend logs
docker-compose ps                 # List running services
docker-compose exec backend bash  # Access backend container

# Git
git status                        # Check status
git add .                         # Stage all changes
git commit -m "message"           # Commit
git push origin develop           # Push to develop branch
git pull origin develop           # Pull latest

# Python
python -m venv venv              # Create virtual env
source venv/bin/activate         # Activate venv (Mac/Linux)
pip install -r requirements.txt  # Install dependencies
pip freeze > requirements.txt    # Save dependencies
pytest                           # Run tests
black app/                       # Format code

# Node.js/npm
npm install                      # Install dependencies
npm run dev                      # Start dev server
npm run build                    # Build for production
npm test                         # Run tests
npm run lint                     # Run linter

# PostgreSQL
psql -U user -d database         # Connect to database
\dt                              # List tables
\q                               # Quit

# Redis
redis-cli                        # Connect to Redis
KEYS *                           # List all keys
FLUSHDB                          # Clear database
```

---

## 13. Resources & Documentation

```
Official Documentation:
├─ React: https://react.dev
├─ FastAPI: https://fastapi.tiangolo.com
├─ Scikit-Learn: https://scikit-learn.org
├─ TensorFlow/Keras: https://tensorflow.org
├─ Recharts: https://recharts.org
├─ Redux: https://redux.js.org
├─ Tailwind CSS: https://tailwindcss.com
└─ PostgreSQL: https://postgresql.org

Project Documentation:
├─ HLD.md (High-Level Design) ← READ THIS FIRST!
├─ TECH_SPEC.md (Technical Specifications)
├─ ARCHITECTURE_ROADMAP.md (Roadmap & Diagrams)
├─ BRD.md (Business Requirements)
└─ README.md (Project readme)

Development Setup:
├─ This file (Developer Quick-Start Guide)
├─ .env.example (Environment variables template)
├─ docker-compose.yml (Local environment config)
└─ Requirements files (Python, Node.js)
```

---

## 14. Getting Help

```
Need help?
├─ 1. Check existing documentation (HLD.md, TECH_SPEC.md)
├─ 2. Search GitHub issues for similar problems
├─ 3. Ask in team Slack/Discord channel
├─ 4. Check error logs (docker-compose logs -f)
├─ 5. Create a new GitHub issue if blocked

Code Review Process:
├─ 1. Create feature branch: git checkout -b feature/my-feature
├─ 2. Make changes & commit: git commit -m "feat: add my feature"
├─ 3. Push to branch: git push origin feature/my-feature
├─ 4. Create Pull Request on GitHub
├─ 5. Wait for 2 approvals + CI/CD to pass
├─ 6. Merge to develop
```

---

**🎉 You're ready to start developing!**

**Next Steps:**
1. ✅ Follow setup instructions above
2. ✅ Run `docker-compose up -d` to start services
3. ✅ Open http://localhost:3000 in browser
4. ✅ Open http://localhost:8000/docs for API documentation
5. ✅ Read HLD.md to understand architecture
6. ✅ Pick a task from the backlog & start coding!

**Happy coding! 🚀**

---

**Questions or feedback?** Open an issue on GitHub or ping the team!

**Last Updated:** 2026-08-03 | **Version:** 1.0
