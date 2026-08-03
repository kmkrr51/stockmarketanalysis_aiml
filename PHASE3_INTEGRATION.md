# Phase 3 & 4 Integration Guide

## Architecture Overview

### Full Stack
```
┌─────────────────────────────────────────┐
│        Frontend (React + Redux)          │
│    http://localhost:3000 (Production)    │
│    http://localhost:5173 (Development)   │
└────────────────────┬────────────────────┘
                     │ HTTP/CORS
                     ▼
┌─────────────────────────────────────────┐
│       Backend (FastAPI + Uvicorn)       │
│       http://localhost:8000             │
│  ┌─────────────────────────────────────┐ │
│  │  10 REST API Endpoints               │ │
│  │  • Stocks (3)                        │ │
│  │  • Predictions (3)                   │ │
│  │  • Models (3)                        │ │
│  │  • Health (1)                        │ │
│  └─────────────────────────────────────┘ │
└────────┬────────────┬──────────┬──────────┘
         │            │          │
         ▼            ▼          ▼
    ┌─────────┐  ┌───────┐  ┌────────────┐
    │PostgreSQL  │ Redis │  │   Celery   │
    │  DB       │ Cache │  │  Workers   │
    └─────────┘  └───────┘  └────────────┘
```

## Component Communication

### Request Flow
```
React Component
  ↓
  Redux Action → Dispatch
  ↓
  API Service (axios) → GET/POST
  ↓
  FastAPI Route → Handler
  ↓
  SQLAlchemy ORM / Model Service
  ↓
  Database / Redis / Celery
  ↓
  Response JSON
  ↓
  Redux Action → Update State
  ↓
  Component Re-render
```

## Frontend-Backend Integration Points

### 1. Stock Management
```
Frontend: Dashboard → API calls
  GET /api/stocks                    // Load stock list
  GET /api/stocks/{ticker}           // Get single stock
  GET /api/stocks/{ticker}/prices    // Get historical data
Backend: Fetches from yfinance, caches in Redis
Response: Stock[], StockPrice[]
Frontend: Renders grid, displays chart
```

### 2. Prediction Workflow
```
Frontend: PredictionsPage → User submits form
  POST /api/predictions/run?ticker=AAPL&...
Backend: Celery queues async task, returns prediction_id
Frontend: useEffect polling loop
  GET /api/predictions/{prediction_id}
Backend: Returns status (queued → processing → completed)
Frontend: When done, renders PredictionChart
```

### 3. Model Comparison
```
Frontend: ModelsPage → User selects ticker
  GET /api/models                              // List all models
  GET /api/models/comparison?ticker=AAPL       // Rankings by MAPE
  GET /api/models/{id}/metrics?ticker=AAPL     // Detailed metrics
Backend: Queries database evaluations, sorts/ranks
Frontend: Renders tables, scatter plots
```

## State Management Pattern

### Redux Flow
```
Component → Dispatch Action
  ↓
Reducer → Update Store
  ↓
Component (useSelector) → Re-render
```

### Example: Running Prediction
```typescript
// Component
dispatch(setLoading(true))
const response = await predictionsAPI.run(ticker, ...)
dispatch(setCurrentPrediction(response.data))

// Polling loop
setInterval(async () => {
  const result = await predictionsAPI.get(predictionId)
  dispatch(setCurrentPrediction(result.data))
  if (result.data.status === 'completed') {
    clearInterval(interval)
  }
}, 2000)

// Selector
const currentPrediction = useAppSelector(s => s.predictions.current)
// Re-renders when state changes
```

## Authentication Flow

### Login (To be implemented in Phase 4)
```
Frontend: LoginForm
  ↓
  POST /api/auth/login (email, password)
  ↓
Backend: Validates, returns JWT token
  ↓
Frontend: Stores token in localStorage
  ↓
Redux: dispatch(setUser({...}))
  ↓
Every request: Authorization: Bearer {token}
  ↓
Auto-logout on 401 response
```

## Error Handling

### API Errors
```
Axios Interceptor
  ↓
  Status 401 → Clear token, redirect to login
  Status 4xx → Show error message
  Status 5xx → Show error, log to backend
  ↓
Redux: dispatch(setError(message))
  ↓
Component: Show ErrorAlert
```

## Performance Considerations

### Frontend
- **Code Splitting** - Routes lazy-loaded (future)
- **Caching** - API responses in Redux store
- **Memoization** - useMemo for expensive calculations
- **Debouncing** - Search input uses useDebounce
- **Polling** - 2-second intervals for predictions

### Backend
- **Database Indexing** - 18 indexes for query performance
- **Caching** - Redis for predictions (1 hour TTL)
- **Async** - Celery for long-running predictions
- **Connection Pooling** - 10 max connections
- **Response Compression** - Gzip for API responses

## Deployment Strategy

### Development
```bash
# Terminal 1: Backend
docker-compose up

# Terminal 2: Frontend
cd frontend && npm run dev
```

### Production (Phase 4)
```bash
# Build frontend
npm run build      # Generates dist/

# Docker containers
docker-compose -f docker-compose.full.yml up

# Ports:
# - Frontend: :3000 (nginx reverse proxy)
# - Backend: :8000 (internal)
# - DB: :5432 (internal)
```

## Environment Configuration

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000/api
VITE_APP_NAME=StockAI
VITE_DEBUG=false
```

### Backend (.env)
```
DATABASE_URL=postgresql://user:pass@postgres:5432/db
REDIS_URL=redis://:pass@redis:6379/0
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
ENVIRONMENT=production
```

## Testing Strategy

### Frontend (Phase 4)
- Unit tests: Jest + React Testing Library
- E2E tests: Cypress for user flows
- Integration tests: Mock API responses

### Backend (Existing)
- Unit tests: pytest
- Integration tests: TestContainers
- Load tests: Locust

## Security Checklist

### Frontend
- [ ] HTTPS in production
- [ ] CSP headers configured
- [ ] XSS protection (React escaping)
- [ ] CSRF tokens if using forms
- [ ] No secrets in client code

### Backend
- [ ] CORS restricted to known origins
- [ ] JWT token validation
- [ ] Rate limiting on endpoints
- [ ] SQL injection prevention (ORM)
- [ ] Password hashing (bcrypt)

## Monitoring & Observability

### Frontend
- [ ] Error tracking (Sentry)
- [ ] Performance monitoring (Web Vitals)
- [ ] User analytics (Mixpanel)
- [ ] Browser console errors

### Backend
- [ ] Application logs (Structured)
- [ ] Database query logs
- [ ] API metrics (Prometheus)
- [ ] Error tracking (Sentry)
- [ ] APM (Application Performance Monitoring)

## Scaling Considerations

### Horizontal Scaling
- **Frontend:** Stateless, deploy to CDN
- **Backend:** Multiple Uvicorn workers, load balancer
- **Celery:** Multiple worker nodes
- **Database:** Read replicas, connection pooling
- **Cache:** Redis cluster for high availability

### Vertical Scaling
- Increase CPU/RAM for workers
- Increase database server capacity
- Increase cache size
- Increase API rate limits

## Troubleshooting Guide

### Common Issues

#### Frontend Can't Connect to API
```bash
# Check backend running
curl http://localhost:8000/api/health

# Check CORS origin in .env
VITE_API_URL=http://localhost:8000/api

# Check proxy in vite.config.ts
```

#### Predictions Stuck on "Processing"
```bash
# Check Celery worker
docker-compose logs celery_worker

# Check Redis connection
redis-cli -a password PING

# Check database
psql -U stockai -d stockmarket_db -c "SELECT * FROM predictions WHERE status='processing';"
```

#### API Returns 500 Errors
```bash
# Check backend logs
docker-compose logs backend

# Check database connection
docker-compose logs postgres

# Check if data initialized
docker-compose exec backend python -c "from database import init_db; init_db()"
```

## Continuous Integration (Phase 4)

### GitHub Actions Workflow
```yaml
On push to main:
  1. Lint frontend (ESLint)
  2. Type-check frontend (TypeScript)
  3. Test backend (pytest)
  4. Build frontend bundle
  5. Build Docker images
  6. Push to Docker registry
  7. Deploy to staging
  8. Run E2E tests
  9. If all pass: Deploy to production
```

## Documentation Links

- **Frontend Setup:** `frontend/FRONTEND_SETUP.md`
- **Phase 3 Complete:** `PHASE3_COMPLETE.md`
- **Phase 3 Quick Start:** `PHASE3_QUICKSTART.md`
- **Architecture Roadmap:** `ARCHITECTURE_ROADMAP.md`
- **High-Level Design:** `HLD.md`
- **Technical Spec:** `TECH_SPEC.md`

---

**Status:** Phase 3 Complete, Ready for Phase 4  
**Updated:** 2026-08-03
