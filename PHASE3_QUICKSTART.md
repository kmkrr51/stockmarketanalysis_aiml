# Phase 3: Frontend & Dashboard - Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Node.js 20+ and npm
- Backend running on `localhost:8000` (or update VITE_API_URL)

### Installation

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Start dev server
npm run dev
```

Open http://localhost:5173 in browser.

---

## Features Overview

### Dashboard
```
📊 Statistics Overview
├── Total Stocks
├── Watchlist Count
├── Available Models (5)
└── Prediction Count

📈 Popular Stocks Grid
├── Ticker & Name
├── Current Price
└── % Change

📉 30-Day Price Chart
└── Line chart with historical data
```

### Predictions Page
```
🔮 Run Prediction Form
├── Stock Ticker Input
├── Training Window (days)
├── Forecast Horizon (days)
└── Model Selection Checkboxes

📊 Real-time Results
├── Status (queued → processing → completed)
├── Confidence Intervals
├── Prediction Chart
└── 4-stat summary

📋 Prediction History
└── List of past predictions (clickable)
```

### Models Page
```
🤖 Available Models Grid
├── Model Name
├── Type (e.g., "LSTM Neural Network")
├── Training Status
└── Last Trained Date

📊 Model Comparison
├── Rankings sorted by MAPE
├── Table with 5 metrics
├── Scatter plot (MAPE vs R²)
└── Information help text
```

### Watchlist & Settings
```
⭐ Watchlist Page
├── Add/Remove stocks
└── Quick stock grid

⚙️ Settings Page
├── User Profile (read-only)
├── Dark Mode Toggle
├── Notification Preferences
└── Logout Button
```

---

## Using the Application

### Run Your First Prediction

1. **Go to Predictions Page**
   - Click "Predictions" in sidebar

2. **Fill Form**
   - Ticker: `AAPL`
   - Training Window: `180` (days)
   - Forecast Horizon: `30` (days)
   - Select models: Choose 3 models

3. **Submit**
   - Click "Run Prediction"
   - Frontend shows "Processing..."

4. **Wait for Results**
   - Auto-refreshes every 2 seconds
   - When status = "completed", chart displays
   - Shows predictions with confidence bands

5. **View Results**
   - Chart shows 30 predicted prices
   - Shaded area = 95% confidence interval
   - Status, execution time, & parameters

### Compare Models

1. **Go to Models Page**
2. **Enter ticker** (e.g., AAPL)
3. **View rankings** sorted by MAPE (ascending)
   - Lower MAPE = more accurate
   - Higher R² = better fit
4. **Check scatter plot**
   - Shows MAPE vs R² trade-off

### Manage Watchlist

1. **Click on stocks in Dashboard**
2. **Click star icon to add**
3. **Go to Watchlist page** to see all

### Toggle Dark Mode

1. **Click moon icon** in header
2. **UI switches to dark theme**
3. **Preference saved in Redux**

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `/` | Focus search |
| `d` | Toggle dark mode |
| `?` | Help menu |
| `Esc` | Close modals |

---

## API Endpoints Reference

### Stock Endpoints
```bash
# List all stocks
curl http://localhost:8000/api/stocks

# Get stock by ticker
curl http://localhost:8000/api/stocks/AAPL

# Get 30-day prices
curl http://localhost:8000/api/stocks/AAPL/prices?days=30
```

### Prediction Endpoints
```bash
# Queue prediction
curl -X POST "http://localhost:8000/api/predictions/run?ticker=AAPL&train_window=180&forecast_horizon=30"

# Get prediction result
curl http://localhost:8000/api/predictions/1

# List predictions
curl "http://localhost:8000/api/predictions?ticker=AAPL&status=completed"
```

### Model Endpoints
```bash
# List models
curl http://localhost:8000/api/models

# Compare models for ticker
curl "http://localhost:8000/api/models/comparison?ticker=AAPL"

# Get model metrics
curl "http://localhost:8000/api/models/1/metrics?ticker=AAPL"
```

---

## Troubleshooting

### "Cannot connect to API"
```bash
# Check backend is running
curl http://localhost:8000/api/health

# Update .env if backend on different port
VITE_API_URL=http://localhost:8000/api
```

### Predictions stuck on "processing"
```bash
# Check backend logs
docker-compose logs backend

# Check Celery worker running
docker-compose logs celery_worker
```

### Dark mode not persisting
```bash
# Clear localStorage
# Open DevTools → Application → localStorage → Clear
# Refresh page
```

### Charts not rendering
```bash
# Check browser console for errors
# Ensure data has required fields: date, price, open, high, low, close, volume

# Verify API response format:
{
  "date": "2024-01-01",
  "open": 150.0,
  "high": 152.0,
  "low": 149.0,
  "close": 151.0,
  "volume": 1000000
}
```

---

## Development Workflow

### Code Structure
```
src/
├── components/    # Reusable UI components
├── pages/         # Full-page components
├── store/         # Redux slices & store
├── services/      # API client
├── hooks/         # Custom React hooks
├── types/         # TypeScript definitions
└── utils/         # Helper functions
```

### Adding a New Feature

1. **Create Redux slice** (if state needed)
   ```typescript
   // store/slices/featureSlice.ts
   const featureSlice = createSlice({...})
   ```

2. **Create component/page**
   ```typescript
   // pages/FeaturePage.tsx
   export const FeaturePage = () => {
     const dispatch = useAppDispatch()
     const state = useAppSelector(s => s.feature)
     return (...)
   }
   ```

3. **Add to routes**
   ```typescript
   // App.tsx
   <Route path="/feature" element={<FeaturePage />} />
   ```

4. **Add API call** (if needed)
   ```typescript
   // services/api.ts
   export const featureAPI = {
     list: () => apiClient.get('/feature'),
   }
   ```

---

## Performance Tips

### Development
- Vite hot reload = instant feedback
- No page reload when editing components
- Preserve state between edits

### Production Build
```bash
npm run build
# Generates optimized dist/ folder
# Ready for deployment
```

### Monitoring
- Check Network tab for slow API calls
- Use React DevTools to profile
- Monitor bundle size: `npm run build`

---

## Environment Variables

```bash
# .env
VITE_API_URL=http://localhost:8000/api
VITE_APP_NAME=StockAI
VITE_DEBUG=false

# .env.production
VITE_API_URL=https://api.stockai.com/api
VITE_DEBUG=false
```

---

## Next Steps

1. **Test all features** - Use checklist below
2. **Customize styling** - Modify Tailwind config
3. **Add authentication** - Implement login/signup
4. **Deploy to production** - Setup CI/CD
5. **Monitor performance** - Add analytics

---

## Feature Checklist

- [ ] Dashboard loads
- [ ] Can select stocks
- [ ] Price chart displays
- [ ] Run prediction succeeds
- [ ] Results chart shows
- [ ] Model comparison works
- [ ] Watchlist saves
- [ ] Dark mode toggles
- [ ] Mobile layout responsive
- [ ] Settings page accessible

---

## Support

For issues or questions:
1. Check FRONTEND_SETUP.md for detailed docs
2. Review PHASE3_COMPLETE.md for architecture
3. Check browser console for errors
4. Run `npm run type-check` for TypeScript errors

---

**Created:** 2026-08-03  
**Status:** ✅ Phase 3 Complete  
**Next:** Phase 4 - Production Deployment
