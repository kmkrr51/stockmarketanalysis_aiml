# Phase 2 Quick Start Guide

This guide will help you get started with Phase 2 ML models and prediction API.

## 📋 Prerequisites

Before starting Phase 2, ensure you have:
- Phase 1 infrastructure running (PostgreSQL, Redis, FastAPI)
- Python 3.12.10 virtual environment configured
- Dependencies installed: `pip install -r requirements.txt`

## 🚀 Quick Start (5 Minutes)

### Step 1: Start Backend Services
```bash
# In one terminal, start Docker containers
docker-compose up -d

# Verify services are running
docker ps
```

### Step 2: Verify Database Models
```bash
# The database should have Model records for all 5 models
# Add them if needed (they're created in init.sql)
```

### Step 3: Train Models on Sample Data
```bash
# Train all 5 models on AAPL stock
python train_models.py --ticker AAPL

# Expected output:
# 🚀 Starting model training for AAPL
# 📥 Fetching 365 days of data for AAPL...
# 🔄 Preprocessing data...
# 🔧 Engineering features...
# 📊 Data split - Train: (335, 50), Test: (30, 50)
#
# 🎯 Training linear_regression...
#   ✅ Training complete
#   📈 Evaluation - MAPE: 2.45%
#
# ... (4 more models)
#
# 📊 TRAINING SUMMARY
# ==================================================
# LINEAR_REGRESSION:
#   MAPE:  2.45%
#   RMSE:  1.23
#   R²:    0.91
#   Dir.Acc: 75.00%
#
# RANDOM_FOREST:
#   MAPE:  2.12%
#   RMSE:  0.98
#   R²:    0.94
#   Dir.Acc: 78.50%
# ... (3 more models)
```

## 📊 Test Prediction API

### Test 1: Queue Predictions
```bash
# Windows PowerShell
$response = curl.exe -X POST "http://localhost:8000/api/predictions/run?ticker=AAPL&train_window=180&forecast_horizon=30" -H "Content-Type: application/json"
echo $response

# Expected response:
# {
#   "status": "queued",
#   "ticker": "AAPL",
#   "prediction_id": 1,
#   "models": ["linear_regression", "random_forest", "xgboost"],
#   "message": "Prediction queued for processing"
# }
```

### Test 2: Check Prediction Status
```bash
# Poll the prediction
curl "http://localhost:8000/api/predictions/1"

# If processing:
# { "status": "processing", "prediction_id": 1 }

# If complete:
# {
#   "id": 1,
#   "status": "completed",
#   "ticker": "AAPL",
#   "predictions": [103.45, 104.12, 105.23, ...],
#   "confidence_upper": [105.2, ...],
#   "confidence_lower": [101.7, ...],
#   "execution_time_ms": 3500
# }
```

### Test 3: List Models
```bash
curl "http://localhost:8000/api/models"

# Response:
# [
#   {
#     "id": 1,
#     "name": "linear_regression",
#     "model_type": "regression",
#     "is_trained": true,
#     "last_trained": "2026-08-03T10:30:00"
#   },
#   ... (4 more models)
# ]
```

### Test 4: Compare Models
```bash
curl "http://localhost:8000/api/models/comparison?ticker=AAPL&days=30"

# Response:
# {
#   "ticker": "AAPL",
#   "comparison": [
#     {
#       "model_name": "random_forest",
#       "mape": 2.12,
#       "rmse": 0.98,
#       "r_squared": 0.94,
#       "directional_accuracy": 78.5,
#       "eval_date": "2026-08-03"
#     },
#     ... (other models)
#   ],
#   "best_model": "random_forest",
#   "best_mape": 2.12
# }
```

### Test 5: Get Model Details
```bash
# Get metrics for model ID 1
curl "http://localhost:8000/api/models/1/metrics?ticker=AAPL"

# Response includes latest metrics and history
```

## 📁 Phase 2 File Structure

```
stockmarketanalysis_aiml/
├── ml_pipeline/
│   ├── base_model.py                    # Abstract model interface
│   ├── models_linear_regression.py      # Linear Regression
│   ├── models_random_forest.py          # Random Forest
│   ├── models_arima.py                  # ARIMA Time Series
│   ├── models_xgboost.py                # XGBoost
│   ├── models_lstm.py                   # LSTM Neural Network
│   ├── model_registry.py                # Model management
│   ├── prediction_service.py            # Prediction orchestration
│   └── metrics.py                       # Evaluation metrics
├── backend/
│   ├── tasks.py                         # Celery async tasks
│   └── routers/
│       ├── predictions.py               # Prediction endpoints
│       └── models.py                    # Model comparison endpoints
├── train_models.py                      # Training script
├── PHASE2_COMPLETE.md                   # This phase summary
└── requirements.txt                     # Dependencies (updated)
```

## 🔧 Model Details

### Model Hyperparameters
```python
# Linear Regression
- No hyperparameters, uses sklearn defaults

# Random Forest
- n_estimators: 100
- max_depth: 20
- n_jobs: -1 (parallel)

# ARIMA
- Auto-select order (max_p=3, max_d=2, max_q=3)
- Uses AIC for selection

# XGBoost
- n_estimators: 100
- max_depth: 7
- learning_rate: 0.1
- objective: 'reg:squarederror'

# LSTM
- LSTM units: 64, 32
- Dropout: 20%
- Epochs: 50
- Batch size: 32
- Optimizer: Adam (lr=0.001)
```

## 🎯 Expected Metrics (AAPL Sample)

When you train on AAPL with default parameters:

```
Linear Regression:  MAPE: 2-4%,   R²: 0.85-0.92
Random Forest:      MAPE: 1.5-3%, R²: 0.90-0.96
ARIMA:              MAPE: 2-5%,   R²: 0.80-0.90
XGBoost:            MAPE: 1.5-3%, R²: 0.90-0.96
LSTM:               MAPE: 2-4%,   R²: 0.85-0.95
```

*Actual results vary by stock and time period*

## 🔄 Training Procedure

Models are trained on:
1. **Historical Data:** 365 days by default (configurable)
2. **Training Set:** 80% (335 days)
3. **Test Set:** 20% (30 days) - for evaluation metrics
4. **Features:** 50+ engineered indicators
5. **Normalization:** Min-max scaling (0-1 range)

Training takes **5-10 minutes** for all 5 models on typical hardware.

## 🐛 Troubleshooting

### Issue: "No module named 'tensorflow'"
**Solution:** Install TensorFlow for Python 3.12
```bash
pip install tensorflow==2.16.0
```

### Issue: "ARIMA model taking too long"
**Solution:** Reduce max_p, max_d, max_q in `models_arima.py`
```python
self.order = self._find_optimal_order(y_series, max_p=2, max_d=1, max_q=2)
```

### Issue: "Prediction endpoint returns 'error'"
**Solution:** Check that:
1. Stock ticker exists in database: `SELECT * FROM stocks WHERE ticker='AAPL'`
2. Models are trained: `python train_models.py`
3. Backend is running: `docker-compose logs backend`

### Issue: Celery task not running
**Solution:** Async tasks are optional. The system falls back to sync execution.
To enable Celery:
```bash
celery -A backend.tasks worker --loglevel=info
```

## 📊 API Documentation

Full OpenAPI documentation available at:
```
http://localhost:8000/docs
```

## 🎓 Learning Resources

### Model Selection Guide
- **Linear Regression:** Simple, fast, baseline
- **Random Forest:** Robust, handles non-linearity
- **ARIMA:** Time series, captures seasonality
- **XGBoost:** High accuracy, complex patterns
- **LSTM:** Captures temporal dependencies

### When to Use Each Model
- **Stock trending up/down:** ARIMA or LSTM
- **Short-term (1-5 days):** Linear Regression
- **Medium-term (1-4 weeks):** Random Forest, XGBoost
- **Long-term (1+ months):** Ensemble of all models

## 🚀 Next Steps (Phase 3)

Once Phase 2 is working:
1. Test with different stocks (GOOGL, MSFT, TSLA)
2. Optimize model hyperparameters
3. Retrain models weekly for latest data
4. Monitor model drift and retraining schedules

Phase 3 will add:
- React frontend for visualization
- Real-time prediction updates
- Model performance dashboard
- Automated retraining pipeline

## ✅ Phase 2 Checklist

After completing this guide:
- [ ] Phase 1 infrastructure is running (docker-compose up -d)
- [ ] Models trained successfully (python train_models.py)
- [ ] Prediction queue works (POST /api/predictions/run)
- [ ] Can retrieve predictions (GET /api/predictions/{id})
- [ ] Model comparison returns results (GET /api/models/comparison)
- [ ] Model list shows training status (GET /api/models)
- [ ] Metrics are calculated correctly
- [ ] Confidence intervals look reasonable (±1-2% of price)

## 📞 Support

For issues or questions:
1. Check logs: `docker-compose logs [service_name]`
2. Review PHASE2_COMPLETE.md for architecture details
3. Check IMPLEMENTATION_PLAN.md for design rationale

---

**Phase 2 Ready!** 🎉  
Next: Phase 3 (Week 7-9) - Frontend & Dashboard
