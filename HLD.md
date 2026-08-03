# High-Level Design (HLD)
## AI-Driven Stock Price Prediction Platform

**Document Version:** 1.0  
**Last Updated:** 2026-08-03  
**Status:** Design Phase

---

## 1. System Architecture Overview

### 1.1 Three-Tier Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CLIENT LAYER (Browser)                    │
│                   React.js SPA (Vite Build)                    │
│  Components: Dashboard, Stock Details, Model Comparison, Charts │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST + WebSocket
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER (Server)                   │
│                    Python/FastAPI Backend                       │
│  Endpoints: Auth, Stock Data, Prediction, Model Metrics, Config │
└────────────────────────────┬────────────────────────────────────┘
                             │ SQL + Redis Clients
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     DATA & ML LAYER (Services)                   │
│  PostgreSQL | Redis | ML Engines (TensorFlow, Scikit-Learn)     │
│  Data Ingestion | Feature Engineering | Model Training | Cache  │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 Component Communication Flow

```
User Actions (Browser)
        ↓
React UI (State Management)
        ↓
REST API Calls / WebSocket Connections
        ↓
FastAPI Route Handlers
        ↓
Business Logic Layer
        ├─→ Data Retrieval (PostgreSQL / Redis)
        ├─→ Feature Engineering (Python)
        ├─→ Model Prediction (ML Engine)
        └─→ Response Formatting (JSON)
        ↓
Response Back to Frontend
        ↓
UI Re-render / Chart Updates
```

---

## 2. Frontend Architecture (React.js)

### 2.1 Project Structure

```
frontend/
├── public/
│   ├── index.html
│   └── assets/
├── src/
│   ├── index.tsx
│   ├── App.tsx
│   ├── components/
│   │   ├── common/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── LoadingSpinner.tsx
│   │   │   └── ErrorBoundary.tsx
│   │   ├── dashboard/
│   │   │   ├── DashboardLayout.tsx
│   │   │   ├── StockSelector.tsx
│   │   │   ├── QuickStats.tsx
│   │   │   └── WatchlistCard.tsx
│   │   ├── charts/
│   │   │   ├── PriceChart.tsx           # Historical + Predicted prices
│   │   │   ├── ModelComparisonChart.tsx # Multi-model overlay
│   │   │   ├── ConfidenceIntervalChart.tsx
│   │   │   └── MetricsVisualization.tsx
│   │   ├── prediction/
│   │   │   ├── PredictionPanel.tsx      # Input controls
│   │   │   ├── ModelSelector.tsx        # Multi-select models
│   │   │   ├── WindowSelector.tsx       # Training window picker
│   │   │   └── PredictionResults.tsx    # Display predictions
│   │   └── modelsComparison/
│   │       ├── ComparisonTable.tsx      # Accuracy metrics table
│   │       ├── AccuracyChart.tsx        # MSE, MAE, MAPE comparison
│   │       ├── PerformanceMetrics.tsx   # Precision, Recall, F1
│   │       └── ModelDetails.tsx         # Individual model info
│   ├── pages/
│   │   ├── HomePage.tsx
│   │   ├── StockDetailPage.tsx
│   │   ├── ModelComparisonPage.tsx
│   │   ├── PortfolioPage.tsx
│   │   └── NotFoundPage.tsx
│   ├── hooks/
│   │   ├── useStockData.ts              # Fetch stock data
│   │   ├── usePrediction.ts             # Trigger predictions
│   │   ├── useWebSocket.ts              # Real-time updates
│   │   └── useLocalStorage.ts           # Persist preferences
│   ├── services/
│   │   ├── api.ts                       # Axios/Fetch client config
│   │   ├── stockService.ts              # Stock API calls
│   │   ├── predictionService.ts         # Prediction API calls
│   │   ├── modelService.ts              # Model comparison API calls
│   │   └── wsService.ts                 # WebSocket connection
│   ├── store/
│   │   ├── slices/
│   │   │   ├── stockSlice.ts
│   │   │   ├── predictionSlice.ts
│   │   │   ├── modelsSlice.ts
│   │   │   └── uiSlice.ts
│   │   └── index.ts                     # Redux store config
│   ├── types/
│   │   ├── stock.types.ts
│   │   ├── prediction.types.ts
│   │   └── model.types.ts
│   ├── utils/
│   │   ├── chartUtils.ts
│   │   ├── formatters.ts
│   │   ├── validators.ts
│   │   └── constants.ts
│   └── styles/
│       └── tailwind.config.js
├── .env.example
├── vite.config.ts
├── tsconfig.json
└── package.json
```

### 2.2 Key React Components

#### **DashboardLayout Component**
- Displays overview of multiple stocks
- Quick access to recent predictions
- Watchlist panel

#### **StockDetailPage Component**
- Historical price chart (Recharts)
- Prediction parameters input form
- Model selector (checkboxes for: Linear Regression, Random Forest, ARIMA, GRU-LSTM, etc.)
- Training window slider (7 days to 5 years)
- "Run Prediction" button

#### **PriceChart Component**
- Renders historical OHLC data
- Overlays predicted prices with confidence intervals (shaded region)
- Toggle to show/hide individual model predictions
- Interactive tooltip showing exact values

#### **ModelComparisonPage Component**
- Table comparing accuracy metrics (MSE, MAE, MAPE, R²) across models
- Bar/Column chart comparing model performance
- Individual model details popup
- Export results to CSV

### 2.3 State Management (Redux)

```typescript
// Store structure
{
  stocks: {
    selectedTicker: string
    historicalData: HistoricalPrice[]
    loading: boolean
    error: string | null
  },
  predictions: {
    predictions: PredictionResult[] // Array for multiple models
    trainWindow: number              // Days
    forecastHorizon: number          // Days to predict
    timestamp: Date
    loading: boolean
  },
  models: {
    availableModels: ModelInfo[]
    selectedModels: string[]        // e.g., ['linear_regression', 'random_forest']
    results: ModelResult[]           // Accuracy metrics
  },
  ui: {
    theme: 'light' | 'dark'
    sidebarOpen: boolean
  }
}
```

### 2.4 Data Flow Example (User runs prediction)

```
1. User selects "AAPL" ticker
2. User sets training window to 180 days
3. User selects models: [Linear Regression, Random Forest, GRU]
4. User clicks "Run Prediction"
5. Frontend dispatches: predictionSlice.runPrediction()
6. API call: POST /api/predictions
   Payload: {ticker, trainWindow: 180, models: [...], forecastHorizon: 30}
7. Backend processes prediction
8. Response: {predictions: [...], metrics: {...}, timestamp}
9. Redux store updates with results
10. React components re-render with new charts/data
```

---

## 3. Backend Architecture (Python/FastAPI)

### 3.1 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                         # FastAPI app initialization
│   ├── config.py                       # Environment config
│   ├── database.py                     # Database connection pool
│   ├── cache.py                        # Redis client
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py                     # Authentication endpoints
│   │   ├── stocks.py                   # Stock data endpoints
│   │   ├── predictions.py              # Prediction endpoints
│   │   ├── models.py                   # Model management endpoints
│   │   └── health.py                   # Health check
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py                 # SQLAlchemy ORM models
│   │   └── schemas.py                  # Pydantic request/response schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── stock_service.py            # Data fetching & caching
│   │   ├── ml_service.py               # ML pipeline orchestration
│   │   ├── prediction_service.py       # Prediction logic
│   │   └── model_comparison_service.py # Model evaluation
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── preprocessing.py            # Feature engineering
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── linear_regression.py    # LR wrapper
│   │   │   ├── random_forest.py        # RF wrapper
│   │   │   ├── arima.py                # ARIMA wrapper
│   │   │   ├── gradient_boosting.py    # XGBoost/LightGBM
│   │   │   ├── lstm_neural_net.py      # TensorFlow LSTM/GRU
│   │   │   └── ensemble.py             # Voting/Stacking ensemble
│   │   ├── training.py                 # Model training pipeline
│   │   ├── evaluation.py               # Metrics computation
│   │   └── prediction.py               # Inference pipeline
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   ├── decorators.py               # Caching, rate limiting
│   │   └── validators.py
│   └── middleware/
│       ├── __init__.py
│       ├── cors.py
│       ├── error_handling.py
│       └── logging.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── .env.example
├── requirements.txt
├── Dockerfile
└── main.py                             # Entry point
```

### 3.2 Core API Endpoints

#### **Stock Data Endpoints**

```
GET  /api/stocks/list
     → Returns list of available stock tickers

GET  /api/stocks/{ticker}/historical
     Query Params: ?start_date=2023-01-01&end_date=2024-01-01
     → Returns OHLCV data (cached in Redis for 1 hour)

GET  /api/stocks/{ticker}/indicators
     Query Params: ?window=30
     → Returns technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands)
```

#### **Prediction Endpoints**

```
POST /api/predictions/run
     Body: {
       ticker: string
       train_window_days: number      (7-1825)
       forecast_horizon_days: number  (1-90)
       models: string[]               (subset of available models)
       include_confidence_intervals: boolean
     }
     → Initiates prediction pipeline
     → Returns: {prediction_id, status}

GET  /api/predictions/{prediction_id}
     → Returns prediction results + metrics (polls until complete)

GET  /api/predictions/results
     Query Params: ?ticker=AAPL&limit=10
     → Returns cached prediction history
```

#### **Model Endpoints**

```
GET  /api/models/available
     → Returns list of all available model types with descriptions

GET  /api/models/comparison
     Query Params: ?ticker=AAPL&date_range=last_30_days
     → Returns comparison metrics for all models on given ticker
     Metrics: {mse, mae, mape, r_squared, rmse, accuracy}

GET  /api/models/{model_name}/details
     → Returns model hyperparameters, training data size, last trained date

POST /api/models/{model_name}/retrain
     Body: {start_date, end_date}
     → Triggers full retraining (async job)
```

#### **Configuration Endpoints**

```
GET  /api/config/prediction-params
     → Returns UI configuration: min/max windows, available models, etc.

POST /api/config/preferences
     Body: {default_models, default_window, auto_refresh}
     → Stores user preferences
```

### 3.3 FastAPI Application Structure

```python
# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_database()
    await init_redis()
    await init_models()  # Load pre-trained models into memory
    yield
    # Shutdown
    await close_database()
    await close_redis()

app = FastAPI(
    title="Stock Price Prediction API",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stocks.router, prefix="/api/stocks", tags=["Stocks"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
app.include_router(models.router, prefix="/api/models", tags=["Models"])
app.include_router(health.router, tags=["Health"])

@app.get("/")
async def root():
    return {"message": "Stock Prediction API v1.0"}
```

---

## 4. Machine Learning Pipeline

### 4.1 Model Architecture Overview

```
Training Pipeline:
┌─────────────┐
│ Stock Data  │
│ (OHLCV)     │
└──────┬──────┘
       │
       ▼
┌──────────────────────────┐
│ Data Preprocessing       │
│ • Normalize/Scale        │
│ • Handle missing values  │
│ • Calculate indicators   │
└──────┬───────────────────┘
       │
       ▼
┌──────────────────────────┐
│ Feature Engineering      │
│ • Technical indicators   │
│ • Lag features          │
│ • Rolling statistics    │
└──────┬───────────────────┘
       │
       ├─────────────┬─────────────┬──────────────┬──────────────┐
       │             │             │              │              │
       ▼             ▼             ▼              ▼              ▼
   ┌────────┐  ┌──────────┐  ┌────────┐  ┌─────────────┐  ┌──────────┐
   │ Linear │  │ Random   │  │ ARIMA  │  │ XGBoost /   │  │ LSTM/GRU │
   │ Regr.  │  │ Forest   │  │        │  │ LightGBM    │  │ Network  │
   └──┬─────┘  └────┬─────┘  └──┬─────┘  └──────┬──────┘  └────┬─────┘
      │             │            │               │             │
      └─────────────┴────────────┴───────────────┴─────────────┘
                          │
                          ▼
                  ┌────────────────────┐
                  │ Model Evaluation   │
                  │ • Cross-validation │
                  │ • Test metrics     │
                  │ • Confidence bounds│
                  └────────┬───────────┘
                           │
                           ▼
                  ┌────────────────────┐
                  │ Model Persistence  │
                  │ (Serialize to disk) │
                  └────────────────────┘
```

### 4.2 Available Models & Specifications

#### **1. Linear Regression (Scikit-Learn)**
- **Best For:** Quick baseline, interpretable trends
- **Input Features:** Technical indicators + lag features
- **Hyperparameters:** fit_intercept, normalize
- **Output:** Point predictions + optional confidence intervals (statistical)
- **Speed:** Very fast (< 100ms inference)
- **Accuracy:** Medium

#### **2. Random Forest (Scikit-Learn)**
- **Best For:** Non-linear patterns, feature importance
- **Input Features:** 20-30 engineered features
- **Hyperparameters:** n_estimators (200), max_depth (15), min_samples_split (5)
- **Output:** Point predictions + feature importance
- **Speed:** Fast (100-500ms inference)
- **Accuracy:** High

#### **3. ARIMA (Statsmodels)**
- **Best For:** Time-series with seasonality
- **Input Features:** Univariate (closing price)
- **Hyperparameters:** (p, d, q) auto-determined via auto_arima or user-specified
- **Output:** Point predictions + confidence intervals (statistical)
- **Speed:** Medium (500ms-2s inference)
- **Accuracy:** High for stationary/differenced series

#### **4. Gradient Boosting (XGBoost / LightGBM)**
- **Best For:** High accuracy, handling complex interactions
- **Input Features:** 50+ engineered features
- **Hyperparameters:** learning_rate (0.1), max_depth (5), num_leaves (31), n_estimators (500)
- **Output:** Point predictions + SHAP values for interpretability
- **Speed:** Fast (200-800ms inference)
- **Accuracy:** Very High

#### **5. LSTM / GRU Neural Network (TensorFlow/Keras)**
- **Best For:** Capturing long-term dependencies, sequence modeling
- **Input Features:** Normalized time-series window (e.g., last 60 days)
- **Architecture:** 
  ```
  Input (60, num_features)
    ↓ [LSTM/GRU layers (2-3)]
    ↓ [Dropout 0.2]
    ↓ [Dense layer (64)]
    ↓ [Dropout 0.2]
    Output (1)  # Next day price
  ```
- **Hyperparameters:** units (64-128), dropout (0.2), learning_rate (0.001), epochs (100-200)
- **Output:** Point predictions
- **Speed:** Medium (500ms-1.5s inference)
- **Accuracy:** Very High

#### **6. Ensemble Model (Voting/Stacking)**
- **Strategy:** Average predictions from top 3-4 models (weighted or unweighted)
- **Hyperparameters:** Model weights, voting strategy (average, median)
- **Output:** Ensemble predictions + individual model outputs
- **Speed:** Sum of component models
- **Accuracy:** Often best overall

### 4.3 Feature Engineering Pipeline

```python
# app/ml/preprocessing.py

class StockDataPreprocessor:
    @staticmethod
    def calculate_technical_indicators(df):
        """
        Input: DataFrame with OHLCV columns
        Output: DataFrame with additional indicator columns
        """
        # Trend indicators
        df['SMA_20'] = df['Close'].rolling(20).mean()
        df['SMA_50'] = df['Close'].rolling(50).mean()
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        df['EMA_26'] = df['Close'].ewm(span=26).mean()
        
        # Momentum indicators
        df['RSI_14'] = calculate_rsi(df['Close'], 14)
        macd, signal, hist = calculate_macd(df['Close'])
        df['MACD'] = macd
        df['MACD_Signal'] = signal
        df['MACD_Hist'] = hist
        
        # Volatility indicators
        df['BB_Upper'], df['BB_Middle'], df['BB_Lower'] = calculate_bollinger_bands(df['Close'])
        df['ATR_14'] = calculate_atr(df['High'], df['Low'], df['Close'], 14)
        
        # Volume indicators
        df['OBV'] = calculate_obv(df['Close'], df['Volume'])
        df['ADX'] = calculate_adx(df['High'], df['Low'], df['Close'], 14)
        
        return df
    
    @staticmethod
    def create_lag_features(df, lags=[1, 2, 5, 10]):
        """Create lagged price features for ML models"""
        for lag in lags:
            df[f'Close_Lag_{lag}'] = df['Close'].shift(lag)
        return df
    
    @staticmethod
    def create_rolling_features(df, windows=[5, 10, 20]):
        """Create rolling window statistics"""
        for window in windows:
            df[f'Close_Rolling_Mean_{window}'] = df['Close'].rolling(window).mean()
            df[f'Close_Rolling_Std_{window}'] = df['Close'].rolling(window).std()
            df[f'Volume_Rolling_Mean_{window}'] = df['Volume'].rolling(window).mean()
        return df
    
    @staticmethod
    def normalize_features(df, method='minmax'):
        """Normalize features for neural networks"""
        from sklearn.preprocessing import MinMaxScaler, StandardScaler
        
        scaler = MinMaxScaler() if method == 'minmax' else StandardScaler()
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        
        return df, scaler
```

### 4.4 Model Training & Evaluation

```python
# app/ml/training.py

class ModelTrainer:
    def __init__(self, ticker: str, train_window_days: int):
        self.ticker = ticker
        self.train_window = train_window_days
        self.test_split = 0.2
        self.models = {}
        self.results = {}
    
    def prepare_data(self):
        """Fetch, preprocess, and split data"""
        # Fetch data
        df = yfinance.download(self.ticker, period=f'{self.train_window + 30}d')
        
        # Preprocess
        df = self.preprocess(df)
        
        # Train-test split
        split_idx = int(len(df) * (1 - self.test_split))
        self.X_train = df[:split_idx].drop('Close', axis=1)
        self.y_train = df[:split_idx]['Close']
        self.X_test = df[split_idx:].drop('Close', axis=1)
        self.y_test = df[split_idx:]['Close']
    
    def train_linear_regression(self):
        """Train Linear Regression model"""
        model = LinearRegression()
        model.fit(self.X_train, self.y_train)
        self.models['linear_regression'] = model
        
        # Evaluate
        y_pred = model.predict(self.X_test)
        metrics = self._calculate_metrics(self.y_test, y_pred)
        self.results['linear_regression'] = metrics
    
    def train_random_forest(self):
        """Train Random Forest model"""
        model = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            n_jobs=-1
        )
        model.fit(self.X_train, self.y_train)
        self.models['random_forest'] = model
        
        y_pred = model.predict(self.X_test)
        metrics = self._calculate_metrics(self.y_test, y_pred)
        self.results['random_forest'] = metrics
    
    def train_arima(self):
        """Train ARIMA model"""
        from statsmodels.auto_arima import auto_arima
        
        model = auto_arima(self.y_train, seasonal=False, stepwise=True)
        model.fit(self.y_train)
        self.models['arima'] = model
        
        # In-sample predictions
        y_pred = model.fittedvalues
        metrics = self._calculate_metrics(self.y_train, y_pred)
        self.results['arima'] = metrics
    
    def train_gradient_boosting(self):
        """Train XGBoost model"""
        import xgboost as xgb
        
        model = xgb.XGBRegressor(
            learning_rate=0.1,
            max_depth=5,
            n_estimators=500,
            random_state=42
        )
        model.fit(self.X_train, self.y_train)
        self.models['xgboost'] = model
        
        y_pred = model.predict(self.X_test)
        metrics = self._calculate_metrics(self.y_test, y_pred)
        self.results['xgboost'] = metrics
    
    def train_lstm(self):
        """Train LSTM/GRU neural network"""
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, GRU, Dense, Dropout
        
        # Reshape data for LSTM (samples, timesteps, features)
        X_train_seq = self._create_sequences(self.X_train, lookback=60)
        X_test_seq = self._create_sequences(self.X_test, lookback=60)
        
        model = Sequential([
            LSTM(128, activation='relu', input_shape=(60, X_train_seq.shape[2]), 
                 return_sequences=True),
            Dropout(0.2),
            LSTM(64, activation='relu'),
            Dropout(0.2),
            Dense(32, activation='relu'),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        model.fit(X_train_seq, self.y_train[60:], epochs=100, batch_size=32, 
                  validation_split=0.1, verbose=0)
        
        self.models['lstm'] = model
        
        y_pred = model.predict(X_test_seq)
        metrics = self._calculate_metrics(self.y_test[60:], y_pred.flatten())
        self.results['lstm'] = metrics
    
    def train_all_models(self):
        """Train all available models in parallel or sequence"""
        self.prepare_data()
        
        # Sequential training (or use concurrent.futures for parallel)
        self.train_linear_regression()
        self.train_random_forest()
        self.train_arima()
        self.train_gradient_boosting()
        self.train_lstm()
        
        return self.results
    
    def _calculate_metrics(self, y_true, y_pred):
        """Calculate evaluation metrics"""
        from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
        
        mse = mean_squared_error(y_true, y_pred)
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        r2 = r2_score(y_true, y_pred)
        
        return {
            'mse': float(mse),
            'mae': float(mae),
            'rmse': float(rmse),
            'mape': float(mape),
            'r_squared': float(r2),
            'train_window_days': self.train_window
        }
    
    @staticmethod
    def _create_sequences(data, lookback=60):
        """Create sequences for LSTM"""
        X, y = [], []
        for i in range(lookback, len(data)):
            X.append(data.iloc[i-lookback:i].values)
            y.append(data.iloc[i].values)
        return np.array(X), np.array(y)
```

### 4.5 Prediction & Inference

```python
# app/ml/prediction.py

class PredictionEngine:
    def __init__(self, ticker: str, models: Dict):
        self.ticker = ticker
        self.models = models  # Loaded pre-trained models
        self.latest_data = None
    
    def predict_multiple_models(
        self, 
        forecast_horizon: int = 30,
        include_confidence: bool = True
    ) -> Dict:
        """Generate predictions from all selected models"""
        
        predictions = {}
        
        # Fetch latest data
        self.latest_data = self._fetch_latest_data()
        
        # Linear Regression
        predictions['linear_regression'] = self._predict_linear_regression(
            forecast_horizon, include_confidence
        )
        
        # Random Forest
        predictions['random_forest'] = self._predict_random_forest(forecast_horizon)
        
        # ARIMA
        predictions['arima'] = self._predict_arima(forecast_horizon, include_confidence)
        
        # XGBoost
        predictions['xgboost'] = self._predict_xgboost(forecast_horizon)
        
        # LSTM
        predictions['lstm'] = self._predict_lstm(forecast_horizon)
        
        return predictions
    
    def _predict_linear_regression(self, horizon: int, include_confidence: bool):
        """Generate LR predictions with optional confidence intervals"""
        model = self.models['linear_regression']
        
        # Prepare features for next horizon
        future_features = self._prepare_features(horizon)
        
        predictions = []
        confidence_upper = []
        confidence_lower = []
        
        for i in range(horizon):
            pred = model.predict([future_features[i]])[0]
            predictions.append(float(pred))
            
            if include_confidence:
                # Statistical confidence interval (±2 std errors)
                std_error = self._calculate_std_error()
                confidence_upper.append(float(pred + 2 * std_error))
                confidence_lower.append(float(pred - 2 * std_error))
        
        return {
            'predictions': predictions,
            'confidence_upper': confidence_upper if include_confidence else None,
            'confidence_lower': confidence_lower if include_confidence else None
        }
    
    def _predict_lstm(self, horizon: int):
        """Generate LSTM predictions"""
        model = self.models['lstm']
        
        # Use last 60 days as input sequence
        current_sequence = self.latest_data[-60:].values
        predictions = []
        
        for _ in range(horizon):
            # Predict next value
            next_pred = model.predict(np.array([current_sequence]), verbose=0)[0][0]
            predictions.append(float(next_pred))
            
            # Slide the window
            current_sequence = np.append(current_sequence[1:], next_pred)
        
        return {'predictions': predictions}
    
    def _predict_ensemble(self, forecast_horizon: int):
        """Weighted ensemble of top models"""
        all_preds = self.predict_multiple_models(forecast_horizon)
        
        # Weight: Random Forest (0.4), XGBoost (0.3), LSTM (0.3)
        ensemble = []
        for i in range(forecast_horizon):
            weighted_pred = (
                0.4 * all_preds['random_forest']['predictions'][i] +
                0.3 * all_preds['xgboost']['predictions'][i] +
                0.3 * all_preds['lstm']['predictions'][i]
            )
            ensemble.append(weighted_pred)
        
        return {'predictions': ensemble}
```

### 4.6 Model Comparison Service

```python
# app/services/model_comparison_service.py

class ModelComparisonService:
    @staticmethod
    def compare_models(
        ticker: str,
        date_range_days: int = 30,
        compare_against: str = 'actual'  # actual prices
    ) -> Dict:
        """
        Compare all models on recent data
        Returns accuracy metrics across all models
        """
        
        # Fetch recent data
        df = self._fetch_recent_data(ticker, date_range_days)
        actual_prices = df['Close'].values
        
        results = {
            'ticker': ticker,
            'date_range_days': date_range_days,
            'models': {},
            'best_model': None,
            'comparison_date': datetime.now().isoformat()
        }
        
        # Generate predictions from each model for the period
        predictions = PredictionEngine(ticker, self.models).predict_multiple_models(
            forecast_horizon=len(df)
        )
        
        # Calculate metrics for each model
        all_metrics = {}
        best_score = float('inf')
        best_model = None
        
        for model_name, preds in predictions.items():
            model_preds = preds['predictions']
            
            # Calculate metrics
            metrics = {
                'mse': mean_squared_error(actual_prices, model_preds),
                'mae': mean_absolute_error(actual_prices, model_preds),
                'rmse': np.sqrt(mean_squared_error(actual_prices, model_preds)),
                'mape': ModelComparisonService.calculate_mape(actual_prices, model_preds),
                'r_squared': r2_score(actual_prices, model_preds),
                'directional_accuracy': ModelComparisonService.calculate_directional_accuracy(
                    actual_prices, model_preds
                )
            }
            
            all_metrics[model_name] = metrics
            
            # Track best model (lowest MAPE)
            if metrics['mape'] < best_score:
                best_score = metrics['mape']
                best_model = model_name
        
        results['models'] = all_metrics
        results['best_model'] = best_model
        
        return results
    
    @staticmethod
    def calculate_directional_accuracy(actual: np.ndarray, predicted: np.ndarray) -> float:
        """Calculate % of correct directional predictions (up/down)"""
        actual_direction = np.diff(actual) > 0
        pred_direction = np.diff(predicted) > 0
        accuracy = np.mean(actual_direction == pred_direction) * 100
        return float(accuracy)
```

---

## 5. Database Schema (PostgreSQL)

### 5.1 Core Tables

```sql
-- Stocks table
CREATE TABLE stocks (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(255),
    sector VARCHAR(100),
    market_cap BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Historical price data
CREATE TABLE stock_prices (
    id SERIAL PRIMARY KEY,
    stock_id INT REFERENCES stocks(id),
    date DATE NOT NULL,
    open DECIMAL(10, 2),
    high DECIMAL(10, 2),
    low DECIMAL(10, 2),
    close DECIMAL(10, 2),
    volume BIGINT,
    adjusted_close DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date)
);

-- Technical indicators (cache)
CREATE TABLE technical_indicators (
    id SERIAL PRIMARY KEY,
    stock_id INT REFERENCES stocks(id),
    date DATE NOT NULL,
    sma_20 DECIMAL(10, 2),
    sma_50 DECIMAL(10, 2),
    ema_12 DECIMAL(10, 2),
    rsi_14 DECIMAL(10, 2),
    macd DECIMAL(10, 2),
    bollinger_upper DECIMAL(10, 2),
    bollinger_lower DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date)
);

-- Prediction results
CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    prediction_uuid UUID UNIQUE,
    stock_id INT REFERENCES stocks(id),
    model_name VARCHAR(50),
    train_window_days INT,
    forecast_horizon_days INT,
    prediction_date DATE,
    predicted_prices DECIMAL(10, 2)[],  -- Array of predictions
    confidence_lower DECIMAL(10, 2)[],
    confidence_upper DECIMAL(10, 2)[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(stock_id, model_name, created_at)
);

-- Model evaluation results
CREATE TABLE model_evaluations (
    id SERIAL PRIMARY KEY,
    stock_id INT REFERENCES stocks(id),
    model_name VARCHAR(50),
    eval_date DATE,
    mse DECIMAL(12, 6),
    mae DECIMAL(12, 6),
    rmse DECIMAL(12, 6),
    mape DECIMAL(12, 6),
    r_squared DECIMAL(12, 6),
    directional_accuracy DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(stock_id, model_name, eval_date)
);

-- Model metadata
CREATE TABLE models (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE,
    display_name VARCHAR(255),
    description TEXT,
    model_type VARCHAR(50),  -- regression, time_series, neural_net
    last_trained TIMESTAMP,
    training_data_size INT,
    hyperparameters JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User preferences
CREATE TABLE user_preferences (
    id SERIAL PRIMARY KEY,
    user_id INT,
    default_models TEXT[],
    default_train_window INT DEFAULT 180,
    auto_refresh_enabled BOOLEAN DEFAULT FALSE,
    theme VARCHAR(10) DEFAULT 'light',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5.2 Indexing Strategy

```sql
-- Speed up common queries
CREATE INDEX idx_stock_prices_date ON stock_prices(stock_id, date DESC);
CREATE INDEX idx_predictions_stock_date ON predictions(stock_id, created_at DESC);
CREATE INDEX idx_evaluations_stock_model ON model_evaluations(stock_id, model_name, eval_date DESC);
CREATE INDEX idx_technical_indicators_date ON technical_indicators(stock_id, date DESC);
```

---

## 6. Caching Strategy (Redis)

### 6.1 Cache Keys & TTL

```python
# Cache structure
CACHE_KEYS = {
    f"stock_prices:{ticker}": 3600,              # 1 hour
    f"indicators:{ticker}": 3600,                # 1 hour
    f"prediction:{ticker}:{model_name}": 7200,   # 2 hours
    f"models:comparison:{ticker}": 1800,         # 30 mins
    f"models:available": 86400,                  # 24 hours
    f"config:prediction_params": 86400,          # 24 hours
}
```

### 6.2 Redis Client Integration

```python
# app/cache.py
import redis
from functools import wraps

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=0,
    decode_responses=True
)

def cache_result(ttl: int = 3600):
    """Decorator to cache function results"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{args}:{kwargs}"
            
            # Try to get from cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            # Compute result
            result = await func(*args, **kwargs)
            
            # Store in cache
            redis_client.setex(cache_key, ttl, json.dumps(result))
            
            return result
        return wrapper
    return decorator
```

---

## 7. API Response Schema

### 7.1 Standard Response Format

```typescript
// types/api.types.ts

interface ApiResponse<T> {
  success: boolean
  data: T
  error?: {
    code: string
    message: string
    details?: Record<string, any>
  }
  metadata?: {
    timestamp: string
    version: string
  }
}

interface PredictionResponse {
  prediction_id: string
  ticker: string
  predictions: {
    [model_name: string]: {
      predictions: number[]
      confidence_lower?: number[]
      confidence_upper?: number[]
      forecast_horizon: number
    }
  }
  metrics: {
    [model_name: string]: {
      mse: number
      mae: number
      rmse: number
      mape: number
      r_squared: number
    }
  }
  created_at: string
  forecast_dates: string[]
}

interface ModelComparisonResponse {
  ticker: string
  comparison_date: string
  date_range_days: number
  models: {
    [model_name: string]: {
      mse: number
      mae: number
      rmse: number
      mape: number
      r_squared: number
      directional_accuracy: number
    }
  }
  best_model: string
  ranking: string[]
}
```

---

## 8. Error Handling & Validation

### 8.1 Exception Hierarchy

```python
# app/exceptions.py

class BaseAPIException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, details: dict = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}

class TickerNotFoundError(BaseAPIException):
    def __init__(self, ticker: str):
        super().__init__(
            code="TICKER_NOT_FOUND",
            message=f"Stock ticker '{ticker}' not found",
            status_code=404
        )

class InvalidPredictionParams(BaseAPIException):
    def __init__(self, message: str):
        super().__init__(
            code="INVALID_PARAMS",
            message=message,
            status_code=422
        )

class ModelTrainingError(BaseAPIException):
    def __init__(self, model_name: str, reason: str):
        super().__init__(
            code="TRAINING_FAILED",
            message=f"Model '{model_name}' training failed: {reason}",
            status_code=500
        )

# Exception handler middleware
@app.exception_handler(BaseAPIException)
async def api_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details
            }
        }
    )
```

### 8.2 Input Validation (Pydantic)

```python
# app/models/schemas.py

class PredictionRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10, regex="^[A-Z0-9]+$")
    train_window_days: int = Field(..., ge=7, le=1825)  # 7 days to 5 years
    forecast_horizon_days: int = Field(..., ge=1, le=90)
    models: List[str] = Field(..., min_items=1)
    include_confidence_intervals: bool = False
    
    @validator('train_window_days')
    def validate_train_window(cls, v):
        if v < 7:
            raise ValueError("Training window must be at least 7 days")
        return v
    
    @validator('models')
    def validate_models(cls, v):
        valid_models = {'linear_regression', 'random_forest', 'arima', 'xgboost', 'lstm'}
        invalid = set(v) - valid_models
        if invalid:
            raise ValueError(f"Invalid models: {invalid}")
        return v
```

---

## 9. Asynchronous Processing

### 9.1 Background Task Queue (Celery + Redis)

```python
# app/tasks.py
from celery import Celery

celery_app = Celery(
    'stock_predictor',
    broker=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/1',
    backend=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/2'
)

@celery_app.task(name='train_all_models')
def train_all_models_task(ticker: str, train_window_days: int):
    """Long-running training task"""
    try:
        trainer = ModelTrainer(ticker, train_window_days)
        results = trainer.train_all_models()
        
        # Store results in DB
        for model_name, metrics in results.items():
            save_model_evaluation(ticker, model_name, metrics)
        
        return {'status': 'success', 'results': results}
    except Exception as e:
        return {'status': 'failed', 'error': str(e)}

@celery_app.task(name='run_prediction')
def run_prediction_task(
    ticker: str,
    train_window_days: int,
    models: List[str],
    forecast_horizon: int,
    prediction_id: str
):
    """Long-running prediction task"""
    try:
        engine = PredictionEngine(ticker, load_models(models))
        predictions = engine.predict_multiple_models(forecast_horizon)
        
        # Store in DB
        store_prediction(prediction_id, ticker, models, predictions)
        
        return {'status': 'success', 'prediction_id': prediction_id}
    except Exception as e:
        update_prediction_status(prediction_id, 'failed', str(e))
        return {'status': 'failed', 'error': str(e)}
```

### 9.2 Prediction Endpoint (Async)

```python
# app/routes/predictions.py

@router.post('/run')
async def run_prediction(request: PredictionRequest):
    """
    Trigger async prediction job
    Returns immediately with prediction_id for polling
    """
    prediction_id = str(uuid.uuid4())
    
    # Queue async task
    task = run_prediction_task.delay(
        ticker=request.ticker,
        train_window_days=request.train_window_days,
        models=request.models,
        forecast_horizon=request.forecast_horizon_days,
        prediction_id=prediction_id
    )
    
    return ApiResponse(
        data={
            'prediction_id': prediction_id,
            'status': 'queued',
            'message': 'Prediction job queued. Poll /predictions/{prediction_id} for status.'
        }
    )

@router.get('/{prediction_id}')
async def get_prediction_status(prediction_id: str):
    """Poll for prediction results"""
    result = get_prediction_from_db(prediction_id)
    
    if not result:
        raise TickerNotFoundError(prediction_id)
    
    return ApiResponse(data=result)
```

---

## 10. Deployment Architecture

### 10.1 Docker Containerization

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Expose port
EXPOSE 8000

# Run FastAPI with uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine as builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production image
FROM node:18-alpine

WORKDIR /app

RUN npm install -g serve

COPY --from=builder /app/dist ./dist

EXPOSE 3000

CMD ["serve", "-s", "dist", "-l", "3000"]
```

### 10.2 Docker Compose (Development)

```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    ports:
      - "5432:5432"
    environment:
      POSTGRES_USER: stock_user
      POSTGRES_PASSWORD: stock_password
      POSTGRES_DB: stock_prediction
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    environment:
      DATABASE_URL: postgresql://stock_user:stock_password@postgres:5432/stock_prediction
      REDIS_URL: redis://redis:6379/0
      ENVIRONMENT: development
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
    environment:
      REACT_APP_API_URL: http://localhost:8000
    volumes:
      - ./frontend:/app

  celery_worker:
    build: ./backend
    command: celery -A app.tasks worker --loglevel=info
    depends_on:
      - postgres
      - redis
    environment:
      DATABASE_URL: postgresql://stock_user:stock_password@postgres:5432/stock_prediction
      REDIS_URL: redis://redis:6379/0

volumes:
  postgres_data:
  redis_data:
```

### 10.3 Production Deployment (Kubernetes)

```yaml
# kubernetes/backend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: stock-predictor-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: api
        image: myrepo/stock-predictor-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: url
        - name: REDIS_URL
          value: redis://redis-service:6379/0
        resources:
          requests:
            cpu: 500m
            memory: 512Mi
          limits:
            cpu: 1000m
            memory: 1Gi
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 30
```

---

## 11. Security Considerations

### 11.1 API Security

```python
# app/security.py
from fastapi_jwt_bearer import HTTPBearer
from fastapi import Depends, HTTPException

security = HTTPBearer()

async def verify_token(credentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Protected routes
@router.post('/predictions/run', dependencies=[Depends(verify_token)])
async def run_prediction(request: PredictionRequest):
    pass
```

### 11.2 Input Validation & Sanitization

- All user inputs validated via Pydantic models
- SQL injection prevention via SQLAlchemy ORM parameterized queries
- Rate limiting on prediction endpoints (max 10 requests per minute per user)
- CORS enabled only for trusted domains
- HTTPS enforced in production

### 11.3 Data Privacy

- Sensitive data (API keys, secrets) stored in environment variables
- Database credentials stored in Kubernetes secrets
- Audit logging for prediction requests
- User data encrypted at rest and in transit

---

## 12. Monitoring & Logging

### 12.1 Logging Strategy

```python
# app/utils/logger.py
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)

# Usage
logger.info("Prediction initiated", extra={
    'ticker': ticker,
    'model': model_name,
    'timestamp': datetime.now().isoformat()
})
```

### 12.2 Monitoring Metrics

```
- API Response Times (latency p50, p95, p99)
- Model Training Duration
- Prediction Accuracy (MSE, MAE, MAPE)
- Cache Hit Ratio
- Database Query Performance
- CPU/Memory Usage
- Error Rates
```

---

## 13. Development Workflow

### 13.1 Directory Structure Summary

```
stock-prediction-app/
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── main.py
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── kubernetes/
├── docker-compose.yml
├── .github/
│   └── workflows/
│       ├── backend-ci.yml
│       └── frontend-ci.yml
├── HLD.md (this document)
├── brd.md
└── README.md
```

### 13.2 Development Environment Setup

```bash
# Clone repo
git clone <repo>
cd stock-prediction-app

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install

# Start services
docker-compose up -d

# Run backend
cd ../backend
uvicorn app.main:app --reload

# Run frontend (new terminal)
cd frontend
npm run dev
```

---

## 14. Performance Considerations

### 14.1 Optimization Strategies

| Component | Strategy | Expected Benefit |
|-----------|----------|------------------|
| Data Fetching | Redis caching, batch queries | 10-100x faster data retrieval |
| Model Inference | Pre-loaded models in memory, GPU support | <500ms inference time |
| Frontend | Code splitting, lazy loading, virtual scrolling | <1.5s page load time |
| Database | Indexing, query optimization, connection pooling | <100ms query time |
| ML Pipeline | Parallel model training, async processing | Multiple models trained simultaneously |

### 14.2 Scalability

- **Horizontal Scaling:** Multiple API servers behind load balancer
- **Vertical Scaling:** Increase CPU/Memory for ML training jobs
- **Async Tasks:** Celery workers for long-running operations
- **Database:** Read replicas for read-heavy workloads

---

## 15. Testing Strategy

### 15.1 Testing Pyramid

```
        ╱╲                   E2E Tests
       ╱  ╲                  (UI flows)
      ╱────╲                 
     ╱      ╲      Integration Tests
    ╱        ╲     (API + DB + ML)
   ╱──────────╲
  ╱            ╲ Unit Tests
 ╱──────────────╲ (Functions, Models)
```

### 15.2 Test Categories

- **Unit Tests:** Model accuracy calculations, feature engineering
- **Integration Tests:** API endpoints, DB operations, cache interactions
- **E2E Tests:** User workflows (select stock → run prediction → view results)
- **Performance Tests:** Response time benchmarks, load testing

---

## 16. Future Enhancements

1. **Real-time Market Data:** WebSocket integration for live price updates
2. **Multi-timeframe Analysis:** Support for hourly, weekly, monthly predictions
3. **Ensemble Auto-Tuning:** Automatic weight optimization for ensemble models
4. **Advanced Neural Networks:** Attention mechanisms, Transformers
5. **Sentiment Analysis:** Incorporate news/social media sentiment
6. **Risk Metrics:** Value at Risk (VaR), Sharpe ratio calculations
7. **Portfolio Optimization:** Suggest asset allocation based on predictions
8. **Mobile App:** Native iOS/Android applications

---

**End of High-Level Design Document**

Version 1.0 | Status: Ready for Development Phase
