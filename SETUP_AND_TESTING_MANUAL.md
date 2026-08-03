# StockAI Setup & Testing Manual

**Complete guide to setup and run StockAI with live stock market data**

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Running the Application](#running-the-application)
6. [Testing with Live Data](#testing-with-live-data)
7. [Common Operations](#common-operations)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Git** - Version control
- **Docker** - Container runtime
- **Docker Compose** - Multi-container orchestration
- **Node.js** - JavaScript runtime (v20+)
- **Python** - For CLI tools (v3.12, optional)

### Installation Commands

#### Windows (PowerShell as Administrator)
```powershell
# Install using chocolatey
choco install docker-desktop nodejs git -y

# Verify installations
docker --version
docker-compose --version
node --version
git --version
```

#### macOS
```bash
# Install using Homebrew
brew install docker docker-compose node git

# Verify installations
docker --version
docker-compose --version
node --version
git --version
```

#### Linux (Ubuntu/Debian)
```bash
# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install Git
sudo apt-get install -y git

# Add user to docker group
sudo usermod -aG docker $USER

# Verify installations
docker --version
docker-compose --version
node --version
git --version
```

---

## System Requirements

### Minimum Resources
- **RAM:** 8 GB (16 GB recommended)
- **CPU:** 4 cores (8 cores recommended)
- **Storage:** 20 GB free disk space
- **Network:** Stable internet connection (for live stock data)

### Recommended Resources
- **RAM:** 16 GB
- **CPU:** 8 cores
- **Storage:** 50 GB SSD
- **Bandwidth:** 10+ Mbps

### Check System Resources

#### Windows (PowerShell)
```powershell
# RAM
$ram = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB
Write-Host "Available RAM: $ram GB"

# Disk Space
$disk = (Get-Volume C).SizeRemaining / 1GB
Write-Host "Free Disk Space: $disk GB"

# CPU Cores
$cpu = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
Write-Host "CPU Cores: $cpu"
```

#### macOS/Linux
```bash
# RAM
free -h

# Disk Space
df -h

# CPU Cores
nproc
```

---

## Installation

### Step 1: Clone the Repository

```bash
# Navigate to workspace directory
cd d:\workspace
# or
cd ~/workspace
# or
cd /home/user/workspace

# Clone repository
git clone https://github.com/yourusername/stockai.git
cd stockai

# Verify directory structure
ls  # macOS/Linux
dir  # Windows
```

**Expected structure:**
```
stockai/
├── backend/
├── frontend/
├── ml_pipeline/
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env
├── .env.example
├── README.md
└── ... (other files)
```

### Step 2: Install Docker Desktop

#### Windows
1. Download [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)
2. Run installer and follow prompts
3. Restart computer when prompted
4. Verify installation:
   ```powershell
   docker --version
   docker run hello-world
   ```

#### macOS
1. Download [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop)
2. Open .dmg file and drag Docker to Applications
3. Open Applications → Docker
4. Verify installation:
   ```bash
   docker --version
   docker run hello-world
   ```

#### Linux
```bash
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo usermod -aG docker $USER
newgrp docker
docker run hello-world
```

### Step 3: Verify All Prerequisites

```bash
# Check Docker
docker --version
docker-compose --version

# Check Node.js
node --version
npm --version

# Check Git
git --version

# Test Docker by pulling an image
docker pull hello-world
docker run hello-world
```

---

## Configuration

### Step 1: Copy Environment Files

```bash
# Navigate to project directory
cd /path/to/stockai

# Copy example env to development env
cp .env.example .env

# Copy example env for backend (if needed)
cp backend/.env.example backend/.env
```

### Step 2: Configure Environment Variables

**Edit `.env` file with your settings:**

```bash
# Windows (PowerShell)
code .env
# or
notepad .env

# macOS/Linux
nano .env
# or
vim .env
```

**Required Configuration:**

```ini
# Application
APP_NAME=StockAI
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Database (default is fine for local dev)
DATABASE_USER=stockai
DATABASE_PASSWORD=localpassword123
DATABASE_NAME=stockmarket_db
DATABASE_URL=postgresql://stockai:localpassword123@postgres:5432/stockmarket_db

# Redis (default is fine for local dev)
REDIS_PASSWORD=localredispass
REDIS_URL=redis://:localredispass@redis:6379/0

# Security
SECRET_KEY=your-local-dev-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_HOURS=24

# CORS (for local development)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,http://127.0.0.1:5173

# Celery
CELERY_BROKER_URL=redis://:localredispass@redis:6379/0
CELERY_RESULT_BACKEND=redis://:localredispass@redis:6379/0
CELERY_WORKERS=2

# ML Configuration
TRAIN_WINDOW_DAYS=180
FORECAST_HORIZON_DAYS=30
CONFIDENCE_LEVEL=0.95

# Frontend
VITE_API_URL=http://localhost:8000/api
VITE_APP_NAME=StockAI
VITE_DEBUG=true
```

### Step 3: Verify Configuration

```bash
# Check if environment variables are set
echo $DATABASE_URL  # macOS/Linux
echo %DATABASE_URL%  # Windows (PowerShell)

# Verify .env file exists
ls -la .env  # macOS/Linux
dir .env    # Windows
```

---

## Running the Application

### Option A: Quick Start (Docker Compose) - RECOMMENDED ⭐

#### Step 1: Start All Services

```bash
# Navigate to project directory
cd /path/to/stockai

# Start all services (Docker will pull images if needed)
docker-compose up -d

# Watch startup logs
docker-compose logs -f

# Press Ctrl+C to stop watching logs
```

**What's starting:**
- PostgreSQL database on port 5432
- Redis cache on port 6379
- Backend API on port 8000
- Frontend dev server on port 5173
- Celery worker (async tasks)

#### Step 2: Verify Services are Running

```bash
# Check all services
docker-compose ps

# Expected output:
# NAME                   STATUS      PORTS
# postgres               Up          5432/tcp
# redis                  Up          6379/tcp
# backend                Up          0.0.0.0:8000->8000/tcp
# celery_worker          Up
# celery_beat            Up
# frontend               Up          0.0.0.0:5173->5173/tcp
```

#### Step 3: Access the Application

Open in browser:
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000/api/health
- **API Docs:** http://localhost:8000/docs (Swagger UI)

#### Step 4: Initialize Test Data

```bash
# Option 1: Let it auto-initialize (recommended)
# The application will create tables on first run

# Option 2: Manual initialization (if needed)
docker-compose exec backend python -c "from backend.database.db import init_db; init_db()"

# Verify database has tables
docker-compose exec postgres psql -U stockai -d stockmarket_db -c "\dt"
```

---

### Option B: Manual Setup (If Docker Issues)

#### Step 1: Install Python Dependencies

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 2: Install Backend Packages

```bash
# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r backend/requirements.txt
```

#### Step 3: Start PostgreSQL (Local or Docker)

```bash
# Using Docker only (PostgreSQL)
docker run -d \
  --name stockai-postgres \
  -e POSTGRES_USER=stockai \
  -e POSTGRES_PASSWORD=localpassword123 \
  -e POSTGRES_DB=stockmarket_db \
  -p 5432:5432 \
  postgres:13-alpine
```

#### Step 4: Start Redis (Docker)

```bash
docker run -d \
  --name stockai-redis \
  -e REDIS_PASSWORD=localredispass \
  -p 6379:6379 \
  redis:7-alpine redis-server --requirepass localredispass
```

#### Step 5: Start Backend Server

```bash
# From project root with venv activated
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Expected output:
# INFO:     Application startup complete
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Step 6: Start Frontend (New Terminal)

```bash
# Open new terminal
cd frontend
npm install
npm run dev

# Expected output:
# ➜  Local:   http://localhost:5173/
# ➜  press h to show help
```

#### Step 7: Start Celery Worker (New Terminal)

```bash
# From project root with venv activated
celery -A backend.celery_app worker --loglevel=info

# Expected output:
# ---------- celery@hostname v5.3.4
# --- ***** -----
# -- ******* ---- [Configuration]
# ---------- [Worker: celery@hostname] Online
```

---

## Testing with Live Data

### Step 1: Test Backend API

#### Check Health
```bash
# Using curl
curl http://localhost:8000/api/health

# Expected response:
# {
#   "status": "healthy",
#   "timestamp": "2024-01-15T10:30:45Z",
#   "version": "1.0.0"
# }
```

#### View API Documentation
```
Open browser: http://localhost:8000/docs
- Interactive Swagger UI
- Try out endpoints
- See request/response examples
```

### Step 2: Test Stock Data Fetching

#### Add a Stock via API

```bash
# Using curl (Windows - PowerShell)
$body = @{
    ticker = "AAPL"
    company_name = "Apple Inc."
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/api/stocks" `
  -Method POST `
  -Body $body `
  -ContentType "application/json" `
  -Headers @{"Authorization" = "Bearer $token"}

# Using curl (macOS/Linux)
curl -X POST http://localhost:8000/api/stocks \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "company_name": "Apple Inc."
  }'
```

#### Get Stock List

```bash
curl http://localhost:8000/api/stocks

# Expected response:
# [
#   {
#     "id": "uuid-here",
#     "ticker": "AAPL",
#     "company_name": "Apple Inc.",
#     "created_at": "2024-01-15T10:30:45Z"
#   }
# ]
```

#### Get Stock Price History

```bash
curl http://localhost:8000/api/stocks/AAPL/prices

# Expected response:
# [
#   {
#     "date": "2024-01-15",
#     "open": 185.23,
#     "high": 187.50,
#     "low": 185.10,
#     "close": 186.75,
#     "volume": 45000000
#   },
#   ...
# ]
```

### Step 3: Test Frontend Application

#### Open Application
```
Browser: http://localhost:5173
```

#### Login/Register
1. Click "Create account" or go to signup
2. Fill in:
   - Username: testuser
   - Email: test@example.com
   - Password: password123
3. Click "Create account"
4. You should be redirected to dashboard

#### Test Dashboard
1. View stock cards
2. Click on a stock to select it
3. See 30-day price chart
4. Check stock prices updating in real-time

### Step 4: Run Live Predictions

#### Method 1: Via Frontend

1. Click "Predictions" in sidebar
2. Enter stock ticker: **AAPL**
3. Set training window: **180 days** (default)
4. Set forecast horizon: **30 days** (default)
5. Select models: Check all 5 models
6. Click "Run Prediction"
7. Watch status change: Queued → Processing → Completed
8. View prediction chart with confidence bands

#### Method 2: Via API

```bash
# Submit prediction request
curl -X POST http://localhost:8000/api/predictions/run \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "train_window": 180,
    "forecast_horizon": 30,
    "model_names": ["linear_regression", "random_forest", "arima", "xgboost", "lstm"]
  }'

# Expected response:
# {
#   "prediction_id": "uuid-here",
#   "status": "queued",
#   "message": "Prediction queued for processing"
# }

# Poll for results (replace uuid-here with actual ID)
curl http://localhost:8000/api/predictions/uuid-here

# Expected response when complete:
# {
#   "id": "uuid-here",
#   "ticker": "AAPL",
#   "status": "completed",
#   "predictions": [...],
#   "confidence_intervals": [...],
#   "created_at": "2024-01-15T10:30:45Z",
#   "completed_at": "2024-01-15T10:35:20Z"
# }
```

### Step 5: Test Model Comparison

#### Via Frontend

1. Click "Models" in sidebar
2. Enter stock ticker: **AAPL**
3. View model rankings (sorted by MAPE)
4. See performance metrics:
   - MAPE (Mean Absolute Percentage Error)
   - R² (Coefficient of Determination)
   - RMSE (Root Mean Squared Error)
   - MAE (Mean Absolute Error)
   - Directional Accuracy
5. View scatter plot (MAPE vs R²)

#### Via API

```bash
# Get models list
curl http://localhost:8000/api/models

# Get model comparison for specific stock
curl http://localhost:8000/api/models/comparison?ticker=AAPL

# Expected response:
# {
#   "ticker": "AAPL",
#   "models": [
#     {
#       "name": "LSTM",
#       "mape": 2.34,
#       "r_squared": 0.96,
#       "rmse": 3.21,
#       "mae": 2.10,
#       "directional_accuracy": 0.87,
#       "rank": 1
#     },
#     ...
#   ]
# }
```

### Step 6: Test with Multiple Stocks

Try different stock tickers:

```
Popular stocks for testing:
- AAPL (Apple)
- MSFT (Microsoft)
- GOOGL (Google)
- AMZN (Amazon)
- TSLA (Tesla)
- SPY (S&P 500 ETF)
- QQQ (Nasdaq 100 ETF)
- NVDA (NVIDIA)
- META (Meta)
- JPM (JPMorgan Chase)
```

#### Test Each Stock

```bash
# For each ticker:
1. Add stock via API or frontend
2. View price history
3. Run prediction
4. Check model comparison
5. Monitor Celery task in logs
```

---

## Common Operations

### Viewing Logs

#### Docker Compose

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs celery_worker

# Follow logs in real-time
docker-compose logs -f backend

# View last N lines
docker-compose logs backend --tail 50

# View logs with timestamps
docker-compose logs --timestamps backend
```

### Database Operations

#### Connect to Database

```bash
# Using Docker
docker-compose exec postgres psql -U stockai -d stockmarket_db

# Using local psql (if installed)
psql -h localhost -U stockai -d stockmarket_db -W

# Enter password: localpassword123
```

#### Common Database Commands

```sql
-- List all tables
\dt

-- Count records in tables
SELECT COUNT(*) FROM stocks;
SELECT COUNT(*) FROM predictions;
SELECT COUNT(*) FROM users;

-- View recent predictions
SELECT id, ticker, status, created_at FROM predictions ORDER BY created_at DESC LIMIT 10;

-- View model evaluations
SELECT model_name, mape, r_squared FROM model_evaluations ORDER BY created_at DESC LIMIT 5;

-- Delete test data (WARNING: clears data)
DELETE FROM predictions WHERE ticker = 'AAPL';
DELETE FROM stocks WHERE ticker = 'AAPL';

-- Exit psql
\q
```

### Cache Operations

#### Connect to Redis

```bash
# Using Docker
docker-compose exec redis redis-cli -a localredispass

# Using redis-cli (if installed)
redis-cli -h localhost -a localredispass
```

#### Common Redis Commands

```bash
# Check memory usage
INFO memory

# List all keys
KEYS *

# Get value
GET prediction:123

# Delete key
DEL prediction:123

# Clear all cache
FLUSHALL

# Set TTL for key
EXPIRE key 3600

# View cache size
DBSIZE

# Exit redis-cli
EXIT
```

### Celery Task Operations

#### Monitor Celery Tasks

```bash
# View active tasks
celery -A backend.celery_app inspect active

# View scheduled tasks
celery -A backend.celery_app inspect scheduled

# Purge queue (removes all tasks)
celery -A backend.celery_app purge

# View worker stats
celery -A backend.celery_app inspect stats

# Real-time task events
celery -A backend.celery_app events
```

---

## Troubleshooting

### Service Won't Start

#### Problem: "docker-compose: command not found"

**Solution:**
```bash
# Install Docker Compose
docker run --rm \
  -v /usr/local/bin:/output \
  -w /output \
  -u root \
  alpine/fluxcd \
  cp /usr/local/bin/docker-compose /output/

# Or use Docker Compose as plugin
docker compose up -d  # (note: space instead of hyphen)
```

#### Problem: "Port already in use"

**Solution:**
```bash
# Find process using port
netstat -tlnp | grep 5173  # macOS/Linux
netstat -ano | findstr :5173  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or change port in docker-compose.yml
# Change "5173:5173" to "5174:5173"
```

### Database Connection Issues

#### Problem: "Cannot connect to database"

**Solution:**
```bash
# Check if postgres is running
docker-compose ps postgres

# Check postgres logs
docker-compose logs postgres

# Restart postgres
docker-compose restart postgres

# Check connection
docker-compose exec postgres pg_isready
```

#### Problem: "Database tables not created"

**Solution:**
```bash
# Initialize database manually
docker-compose exec backend python -c "from backend.database.db import init_db; init_db()"

# Or run migrations if using Alembic
docker-compose exec backend alembic upgrade head

# Verify tables created
docker-compose exec postgres psql -U stockai -d stockmarket_db -c "\dt"
```

### API Issues

#### Problem: "API returns 500 error"

**Solution:**
```bash
# Check backend logs
docker-compose logs backend

# Look for error messages and traceback
# Common issues:
# - Database not connected
# - Redis not running
# - Environment variables not set
```

#### Problem: "CORS error in browser"

**Solution:**
```bash
# Check CORS_ORIGINS in .env
echo $CORS_ORIGINS

# Should include:
# http://localhost:5173
# http://127.0.0.1:5173

# Update if needed and restart
docker-compose restart backend
```

### Frontend Issues

#### Problem: "Blank page or 404 error"

**Solution:**
```bash
# Check frontend logs
docker-compose logs frontend

# Clear cache
npm cache clean --force

# Rebuild
npm run build

# Restart
docker-compose restart frontend
```

#### Problem: "API calls returning 401 Unauthorized"

**Solution:**
```bash
# 1. Make sure you're logged in
# 2. Check localStorage for token
# - Open DevTools (F12)
# - Go to Application → LocalStorage
# - Check if 'token' exists

# 3. If no token, login again
# 4. If token exists but still 401, token might be expired
# - Clear localStorage and login again
```

### Performance Issues

#### Problem: "Prediction takes too long"

**Solution:**
```bash
# Check Celery workers are running
docker-compose ps celery_worker

# Check Celery logs
docker-compose logs celery_worker

# Monitor system resources
docker stats

# If CPU/Memory high:
# - Reduce TRAIN_WINDOW_DAYS in .env
# - Reduce number of models to train
# - Increase server resources
```

#### Problem: "High memory usage"

**Solution:**
```bash
# Check container memory
docker stats

# Check individual service
docker stats stockai-backend

# Reduce memory usage:
# - Restart containers: docker-compose restart
# - Clear cache: redis-cli FLUSHALL
# - Reduce Celery workers: CELERY_WORKERS=1
```

### Data Issues

#### Problem: "No stock data appearing"

**Solution:**
```bash
# Check stocks table
docker-compose exec postgres psql -U stockai -d stockmarket_db \
  -c "SELECT * FROM stocks LIMIT 5;"

# If empty, add stocks
curl -X POST http://localhost:8000/api/stocks \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL", "company_name": "Apple Inc."}'

# Check price history
curl http://localhost:8000/api/stocks/AAPL/prices
```

#### Problem: "Predictions not running"

**Solution:**
```bash
# Check if Celery worker is running
docker-compose logs celery_worker

# Check Redis connection
docker-compose exec redis redis-cli -a localredispass PING

# Check prediction status
curl http://localhost:8000/api/predictions

# Monitor queue
celery -A backend.celery_app inspect active
```

---

## Advanced Testing

### Load Testing

#### Test API under load

```bash
# Install Apache Bench
apt-get install apache2-utils  # Linux
brew install ab  # macOS

# Run simple load test
ab -n 100 -c 10 http://localhost:8000/api/stocks

# Run with custom request
ab -n 1000 -c 50 -p data.json http://localhost:8000/api/predictions/run
```

### Testing with Real Market Data

#### Test with different timeframes

```bash
# Test with different train_window values
curl -X POST http://localhost:8000/api/predictions/run \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "train_window": 90,
    "forecast_horizon": 14,
    "model_names": ["linear_regression"]
  }'

# Test with different forecast_horizon
curl -X POST http://localhost:8000/api/predictions/run \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "train_window": 365,
    "forecast_horizon": 60,
    "model_names": ["lstm"]
  }'
```

#### Test with multiple stocks

```bash
# Create script to test multiple stocks
for ticker in AAPL MSFT GOOGL AMZN TSLA
do
  echo "Testing $ticker..."
  curl -X POST http://localhost:8000/api/predictions/run \
    -H "Content-Type: application/json" \
    -d "{
      \"ticker\": \"$ticker\",
      \"train_window\": 180,
      \"forecast_horizon\": 30,
      \"model_names\": [\"linear_regression\"]
    }"
  sleep 5
done
```

---

## Cleanup & Shutdown

### Stopping Services

```bash
# Stop all services (keeps data)
docker-compose stop

# Stop and remove containers (keeps data)
docker-compose down

# Remove everything including volumes (DELETES DATA)
docker-compose down -v

# Remove specific service
docker-compose stop backend
docker-compose rm backend
```

### Cleanup Unused Docker Resources

```bash
# Remove unused containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a
```

### Backup Data Before Cleanup

```bash
# Backup database
docker-compose exec postgres pg_dump -U stockai stockmarket_db > backup.sql

# Backup to gzip
docker-compose exec postgres pg_dump -U stockai stockmarket_db | gzip > backup.sql.gz

# Restore from backup
gunzip -c backup.sql.gz | docker-compose exec -T postgres psql -U stockai stockmarket_db
```

---

## Quick Reference

### Essential Commands

```bash
# Start application
docker-compose up -d

# Stop application
docker-compose stop

# View status
docker-compose ps

# View logs
docker-compose logs -f backend

# Access database
docker-compose exec postgres psql -U stockai -d stockmarket_db

# Access Redis
docker-compose exec redis redis-cli -a localredispass

# Run prediction
curl -X POST http://localhost:8000/api/predictions/run \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL", "train_window": 180, "forecast_horizon": 30, "model_names": ["lstm"]}'
```

### URLs & Ports

| Service | URL | Port |
|---------|-----|------|
| Frontend | http://localhost:5173 | 5173 |
| Backend API | http://localhost:8000 | 8000 |
| API Docs | http://localhost:8000/docs | 8000 |
| Database | localhost | 5432 |
| Redis | localhost | 6379 |

### Test Data Login

```
Email: test@example.com
Password: password123
```

### Useful Paths

```
Backend: ./backend/
Frontend: ./frontend/
Configuration: ./.env
Docker: ./docker-compose.yml
Documentation: ./*.md
```

---

## Testing Checklist

- [ ] Docker installed and running
- [ ] All services started (docker-compose ps)
- [ ] Backend health check passing
- [ ] Frontend loads at localhost:5173
- [ ] Can login/register user
- [ ] Can add stocks
- [ ] Can view stock prices
- [ ] Can run predictions
- [ ] Can view model comparisons
- [ ] Database has data (psql)
- [ ] Redis cache working
- [ ] Celery workers active
- [ ] No errors in logs

---

## Next Steps

1. ✅ Setup complete
2. ✅ Services running
3. ✅ Test with live data
4. **Next:** Review [PHASE3_INTEGRATION.md](PHASE3_INTEGRATION.md) for architecture details
5. **Next:** Check [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for production setup

---

## Support & Help

### If Something Goes Wrong

1. **Check Logs:** `docker-compose logs -f`
2. **Restart Service:** `docker-compose restart <service>`
3. **Check .env:** Verify environment variables
4. **Restart Everything:** `docker-compose down && docker-compose up -d`
5. **See Troubleshooting Section** above

### Common Solution: Restart Everything

```bash
# Complete restart
docker-compose down
docker volume prune
docker-compose up -d

# Watch logs
docker-compose logs -f
```

---

**Last Updated:** 2026-08-03  
**Status:** Ready for testing  
**Questions?** Check [README.md](README.md) or [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)
