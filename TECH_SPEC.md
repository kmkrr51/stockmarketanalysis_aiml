# Technical Requirements & Dependencies

**Version:** 1.0  
**Last Updated:** 2026-08-03

---

## 1. Frontend Technology Stack

### 1.1 Core Dependencies

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "redux": "^4.2.1",
    "react-redux": "^8.1.3",
    "@reduxjs/toolkit": "^1.9.7",
    "axios": "^1.6.2",
    "recharts": "^2.10.3",
    "tailwindcss": "^3.3.6",
    "shadcn-ui": "latest",
    "@tanstack/react-query": "^5.28.0",
    "zustand": "^4.4.7",
    "zod": "^3.22.4",
    "date-fns": "^2.30.0"
  },
  "devDependencies": {
    "vite": "^5.0.8",
    "typescript": "^5.3.3",
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "eslint": "^8.55.0",
    "prettier": "^3.11.0",
    "vitest": "^1.1.0",
    "@testing-library/react": "^14.1.2"
  }
}
```

### 1.2 Frontend Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 18+ | Runtime environment |
| npm | 9+ | Package manager |
| Vite | 5.0+ | Build tool (fast dev server) |
| TypeScript | 5.3+ | Type safety |
| Tailwind CSS | 3.3+ | Styling |
| Recharts | 2.10+ | Interactive charts |

---

## 2. Backend Technology Stack

### 2.1 Core Python Dependencies

```txt
# requirements.txt

# Core Framework
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0

# Database
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.13.0

# Caching & Task Queue
redis==5.0.1
celery==5.3.4

# ML Libraries
scikit-learn==1.3.2
pandas==2.1.3
numpy==1.26.2
tensorflow==2.14.0
statsmodels==0.13.5
xgboost==2.0.3
lightgbm==4.0.0
yfinance==0.2.32

# Data & Time Series
pytz==2023.3
python-dateutil==2.8.2

# Utilities
requests==2.31.0
aiofiles==23.2.1
python-multipart==0.0.6

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0

# Security
python-jose==3.3.0
passlib==1.7.4
PyJWT==2.8.1

# Logging & Monitoring
python-json-logger==2.0.7

# WebSocket
websockets==12.0
```

### 2.2 System Requirements

| Component | Specification |
|-----------|---------------|
| Python | 3.10+ |
| PostgreSQL | 13+ |
| Redis | 7.0+ |
| Memory (Dev) | 8GB minimum |
| Memory (Prod) | 16GB+ |
| GPU (Optional) | CUDA 11.8+ for TensorFlow |
| Disk Space | 10GB+ (models & data cache) |

### 2.3 ML Library Versions & Compatibility

```
TensorFlow 2.14.0
  └── Keras included (no separate install needed)
  └── Supports: LSTM, GRU, Dense layers
  └── GPU Support: CUDA 11.8, cuDNN 8.6+

Scikit-Learn 1.3.2
  └── Linear Regression, Random Forest, etc.
  └── No GPU acceleration (CPU only)

Statsmodels 0.13.5
  └── ARIMA models
  └── Time series analysis

XGBoost 2.0.3
  └── Gradient Boosting
  └── Optional GPU support

LightGBM 4.0.0
  └── Alternative to XGBoost
  └── Faster training on large datasets
```

---

## 3. Infrastructure Requirements

### 3.1 Development Environment

```
┌─────────────────────────────────────────┐
│     Docker Desktop / Docker Engine      │
├─────────────────────────────────────────┤
│ • PostgreSQL 15 container               │
│ • Redis 7 container                     │
│ • Python 3.11 for local development     │
└─────────────────────────────────────────┘
```

### 3.2 Production Environment (Cloud)

**Option A: AWS**
- EC2 (2x t3.xlarge for API servers)
- RDS PostgreSQL (db.t3.large, multi-AZ)
- ElastiCache Redis (cache.t3.medium)
- S3 for model storage
- CloudFront for CDN
- Application Load Balancer

**Option B: Azure**
- App Service (Premium tier, 2 instances)
- Azure Database for PostgreSQL
- Azure Cache for Redis
- Azure Blob Storage for models
- Application Gateway
- Azure Front Door for CDN

**Option C: Google Cloud**
- Cloud Run (auto-scaling)
- Cloud SQL for PostgreSQL
- Memorystore for Redis
- Cloud Storage for models
- Cloud Load Balancing

### 3.3 Storage Requirements

```
Model Files:
  • Linear Regression: 500 KB
  • Random Forest: 50 MB
  • ARIMA: 200 KB
  • XGBoost: 100 MB
  • LSTM (TensorFlow): 500 MB
  ├─ Total: ~650 MB per ticker pair
  └─ With 100 tickers: ~65 GB

Database:
  • Stock prices (5 years): ~100 MB per ticker
  • Technical indicators cache: ~50 MB per ticker
  • Prediction history: ~1 GB (with 10k predictions)
  ├─ With 100 tickers: ~15-20 GB
  └─ Backup storage (3x): ~60 GB

Redis Cache:
  • Stock prices cache: 100-500 MB
  • Prediction cache: 100-200 MB
  ├─ Total: ~500 MB - 1 GB
```

---

## 4. API Specifications

### 4.1 RESTful Endpoints Summary

```
STOCKS
├── GET    /api/stocks/list                          → List all tickers
├── GET    /api/stocks/{ticker}/historical           → Fetch OHLCV data
├── GET    /api/stocks/{ticker}/indicators           → Technical indicators
└── GET    /api/stocks/{ticker}/latest               → Latest price & snapshot

PREDICTIONS
├── POST   /api/predictions/run                       → Start prediction job
├── GET    /api/predictions/{prediction_id}          → Poll for results
├── GET    /api/predictions/results                  → Prediction history
└── DELETE /api/predictions/{prediction_id}          → Cancel/delete

MODELS
├── GET    /api/models/available                     → List all models
├── GET    /api/models/comparison                    → Compare model performance
├── GET    /api/models/{model_name}/details          → Model metadata
├── POST   /api/models/{model_name}/retrain          → Trigger retraining
└── GET    /api/models/{model_name}/status           → Training status

CONFIGURATION
├── GET    /api/config/prediction-params             → UI configuration
├── POST   /api/config/preferences                   → Save user preferences
└── GET    /api/config/system-info                   → System health/stats

HEALTH
├── GET    /api/health                               → Service health check
├── GET    /api/health/db                            → Database connectivity
└── GET    /api/health/cache                         → Redis connectivity
```

### 4.2 Authentication

```
Method: JWT Bearer Token
Header: Authorization: Bearer {token}
Expiry: 24 hours
Refresh: Via refresh_token endpoint
Scopes: [read, write, admin]
```

---

## 5. Database Specifications

### 5.1 PostgreSQL Configuration

```sql
-- Recommended settings for production
shared_buffers = 256MB           # 25% of system RAM
effective_cache_size = 1GB       # 50-75% of system RAM
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
random_page_cost = 1.1

-- Connection pooling (via PgBouncer)
max_db_connections = 50
default_pool_size = 25
reserve_pool_size = 5
```

### 5.2 Data Retention Policy

```
Stock Prices:
  └─ Keep: 10 years of historical data
  └─ Archive: Before 10 years to S3

Predictions:
  └─ Keep: 2 years in main DB
  └─ Archive: Older predictions to cold storage

Model Evaluations:
  └─ Keep: 1 year
  └─ Aggregate: Summarize monthly after 3 months

Technical Indicators:
  └─ Compute: On-demand (not stored)
  └─ Cache: 1 hour in Redis
```

---

## 6. Performance Targets

### 6.1 Latency Requirements

| Operation | Target | Acceptable Range |
|-----------|--------|------------------|
| Get stock list | 100ms | 50-200ms |
| Fetch historical prices | 200ms | 100-500ms |
| Calculate indicators | 150ms | 100-300ms |
| Run single model prediction | 1s | 0.5-3s |
| Run all models (async) | 3s | 1-5s (initial response) |
| Model comparison query | 500ms | 200-1000ms |

### 6.2 Throughput Requirements

| Metric | Target |
|--------|--------|
| Concurrent API connections | 50 |
| Prediction requests/minute | 30 |
| Historical data requests/minute | 100 |
| WebSocket connections | 20 |

### 6.3 Availability Requirements

| SLA | Target |
|-----|--------|
| Uptime | 99.5% (monthly) |
| RTO (Recovery Time Objective) | 15 minutes |
| RPO (Recovery Point Objective) | 1 hour |
| Max latency for 95% requests | 2 seconds |

---

## 7. Security & Compliance Requirements

### 7.1 Encryption

```
In Transit:
  ├─ HTTPS/TLS 1.3
  ├─ All API endpoints HTTPS only
  └─ WebSocket over WSS

At Rest:
  ├─ Database: Encryption at rest (RDS encrypted volumes)
  ├─ Redis: Encrypted snapshots
  └─ File storage: S3 Server-Side Encryption (SSE-S3)
```

### 7.2 Authentication & Authorization

```
API Authentication:
  ├─ JWT tokens for stateless auth
  ├─ Rate limiting: 10 requests/min per IP
  └─ CORS: Whitelist specific domains

Database Access:
  ├─ Principle of least privilege
  ├─ Separate DB user for app
  └─ Encrypted connection string (RDS Proxy)
```

### 7.3 Data Protection

```
User Data:
  ├─ No personal data stored
  ├─ IP address logging (audit)
  └─ 30-day log retention

API Keys/Secrets:
  ├─ Environment variables (12-factor app)
  ├─ Kubernetes secrets for production
  └─ Rotation: Every 90 days
```

### 7.4 Compliance

```
GDPR:
  ├─ Data minimization (no user profiles)
  ├─ Right to be forgotten (no personal data)
  └─ Privacy notice on UI

CCPA:
  ├─ Transparency about data collection
  └─ Opt-out mechanisms (if applicable)

Financial Compliance:
  ├─ Disclaimer: Not financial advice
  ├─ Audit trail for predictions
  └─ No real trade execution
```

---

## 8. ML Model Specifications

### 8.1 Input Features

```
Feature Vector (after preprocessing):
  ├─ Trend Indicators (7)
  │  ├─ SMA_20, SMA_50, EMA_12, EMA_26
  │  └─ Price rate of change (ROC)
  ├─ Momentum Indicators (5)
  │  ├─ RSI_14, MACD, MACD_Signal, Stochastic %K
  │  └─ Williams %R
  ├─ Volatility Indicators (4)
  │  ├─ Bollinger Bands (Upper, Middle, Lower)
  │  └─ ATR_14
  ├─ Volume Indicators (3)
  │  ├─ OBV, ADX, On-Balance Volume Ratio
  ├─ Lag Features (5)
  │  ├─ Close[t-1], Close[t-2], Close[t-5], Close[t-10]
  └─ Time Features (3)
     └─ Day of week, Month, Quarter
```

### 8.2 Output Specifications

```
Prediction Output:
  ├─ Next 1-90 days of prices
  ├─ Point forecast
  ├─ Confidence intervals (80%, 95%)
  ├─ Prediction uncertainty (std dev)
  └─ Forecast quality metric (0-1)

Accuracy Metrics:
  ├─ MSE (Mean Squared Error)
  ├─ MAE (Mean Absolute Error)
  ├─ RMSE (Root Mean Squared Error)
  ├─ MAPE (Mean Absolute Percentage Error)
  ├─ R² Score (Coefficient of Determination)
  └─ Directional Accuracy (% correct direction)
```

### 8.3 Model Training Specifications

```
Training Data:
  ├─ Minimum: 50 days of data
  ├─ Maximum: 5 years (1825 days)
  ├─ Test split: 80/20
  ├─ Validation: Cross-validation (5-fold)
  └─ Retraining: Daily or on-demand

Hyperparameter Tuning:
  ├─ Grid search or random search
  ├─ Optimization metric: MAPE (minimize)
  └─ Tuning frequency: Weekly
```

---

## 9. CI/CD Requirements

### 9.1 Pipeline Stages

```
TRIGGER: Git push to main/develop
  │
  ├─ LINT & FORMAT
  │  ├─ Backend: pylint, black, flake8
  │  └─ Frontend: eslint, prettier
  │
  ├─ SECURITY SCAN
  │  ├─ Dependency check (npm audit, pip audit)
  │  ├─ SAST: SonarQube or similar
  │  └─ Secret scanning
  │
  ├─ BUILD
  │  ├─ Backend: pip install, run tests
  │  └─ Frontend: npm install, vite build
  │
  ├─ UNIT TESTS
  │  ├─ Backend: pytest (coverage > 80%)
  │  └─ Frontend: vitest (coverage > 80%)
  │
  ├─ INTEGRATION TESTS
  │  ├─ API endpoint tests
  │  └─ Database migration tests
  │
  ├─ BUILD DOCKER IMAGES
  │  ├─ Backend image
  │  └─ Frontend image
  │
  └─ DEPLOY (if all pass)
     ├─ Staging: Deploy to staging environment
     ├─ E2E TESTS: Run on staging
     └─ Production: Manual approval → deploy
```

### 9.2 Testing Coverage Requirements

```
Backend:
  ├─ Unit tests: > 80% coverage
  ├─ Integration tests: All API endpoints
  ├─ ML tests: Model training & inference
  └─ Performance tests: Load & stress testing

Frontend:
  ├─ Unit tests: > 75% coverage
  ├─ Component tests: All components
  ├─ Integration tests: API integration
  └─ E2E tests: Key user workflows
```

---

## 10. Monitoring & Observability

### 10.1 Metrics to Track

```
Application Metrics:
  ├─ Request rate (req/sec)
  ├─ Response time (p50, p95, p99)
  ├─ Error rate (5xx, 4xx)
  ├─ Cache hit ratio
  └─ Database connection pool usage

ML Metrics:
  ├─ Model prediction latency
  ├─ Model accuracy (MAPE, MAE)
  ├─ Training job duration
  ├─ Data quality score
  └─ Feature importance distribution

Infrastructure Metrics:
  ├─ CPU usage
  ├─ Memory usage
  ├─ Disk I/O
  ├─ Network bandwidth
  └─ Database query time
```

### 10.2 Logging Requirements

```
Log Levels:
  ├─ ERROR: Failed requests, exceptions
  ├─ WARN: Slow queries, degraded performance
  ├─ INFO: Request start/end, model training
  └─ DEBUG: Detailed execution traces

Log Format: JSON (structured logging)
Retention: 30 days in hot storage, 1 year in cold
Aggregation: ELK Stack / Datadog / Cloudwatch
```

---

## 11. Development Tools & Configuration

### 11.1 Recommended IDEs/Editors

```
Backend Development:
  ├─ PyCharm Professional (recommended)
  ├─ VS Code with Python extensions
  └─ Vim/Neovim with LSP

Frontend Development:
  ├─ VS Code (recommended)
  ├─ WebStorm
  └─ Vim/Neovim with TypeScript support
```

### 11.2 Git Workflow

```
Branching Strategy: Git Flow
  ├─ main: Production releases (protected)
  ├─ develop: Integration branch
  ├─ feature/*: Feature development
  └─ hotfix/*: Production bug fixes

PR Requirements:
  ├─ Code review (2 approvals)
  ├─ CI/CD pipeline pass
  ├─ Test coverage > 80%
  └─ No conflicts with target branch
```

---

## 12. Documentation Standards

### 12.1 Code Documentation

```
Backend:
  ├─ Docstrings: Google style
  ├─ Type hints: Required
  └─ README.md in backend/ folder

Frontend:
  ├─ JSDoc comments
  ├─ TypeScript types
  └─ README.md in frontend/ folder

API:
  ├─ Swagger/OpenAPI documentation
  ├─ Example requests/responses
  └─ Error code reference
```

### 12.2 Architecture Documentation

```
Project Documentation:
  ├─ HLD.md: High-level design
  ├─ BRD.md: Business requirements
  ├─ TECH_SPEC.md: Technical specifications (this file)
  ├─ DEPLOYMENT.md: Deployment guide
  └─ CONTRIBUTING.md: Developer guidelines
```

---

## 13. Budget & Resource Estimation

### 13.1 Development Effort (Team of 5)

```
Phase 1: Foundation (4 weeks)
  ├─ Backend API setup: 1 dev
  ├─ Database schema: 1 dev
  ├─ Frontend scaffold: 1 dev
  └─ ML pipeline: 2 devs

Phase 2: Features (6 weeks)
  ├─ API endpoints: 1.5 devs
  ├─ Frontend components: 1.5 devs
  ├─ Model training: 1.5 devs
  └─ Testing & QA: 0.5 dev

Phase 3: Polish & Deploy (4 weeks)
  ├─ Performance optimization
  ├─ Security audit
  ├─ Documentation
  └─ Production deployment

Total: ~14 weeks (3.5 months)
```

### 13.2 Infrastructure Costs (Monthly, AWS)

```
Compute:
  ├─ EC2 (t3.xlarge × 2): $250
  └─ Auto Scaling: +$100

Database:
  ├─ RDS PostgreSQL (db.t3.large): $150
  └─ Automated backups: $50

Cache:
  ├─ ElastiCache Redis (cache.t3.medium): $80
  └─ Backup/replication: $20

Storage:
  ├─ S3 (100 GB): $20
  └─ Data transfer: $50

Other:
  ├─ Load Balancer: $25
  ├─ Monitoring (CloudWatch): $50
  └─ Misc: $50

Total: ~$845/month (~$10k/year)
```

---

**End of Technical Requirements Document**
