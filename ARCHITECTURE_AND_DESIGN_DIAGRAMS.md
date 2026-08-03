# StockAI Architecture & Design Diagrams

**Visual representations of the complete end-to-end application architecture, data flows, and design patterns**

---

## Table of Contents
1. [System Architecture Diagram](#system-architecture)
2. [High-Level Data Flow](#high-level-data-flow)
3. [Component Interaction Diagram](#component-interaction)
4. [ML Pipeline Flow](#ml-pipeline-flow)
5. [API Endpoint Architecture](#api-endpoint-architecture)
6. [Database Schema Relationships](#database-schema)
7. [User Authentication Flow](#user-authentication-flow)
8. [Real-Time Prediction Workflow](#real-time-prediction-workflow)
9. [Frontend Component Architecture](#frontend-component-architecture)
10. [Deployment Architecture](#deployment-architecture)
11. [Model Training & Evaluation Pipeline](#model-training-evaluation)
12. [Cache & Queue Architecture](#cache-queue-architecture)

---

## System Architecture Diagram {#system-architecture}

```mermaid
graph TB
    Client["🌐 Client Browser<br/>React 18 + TypeScript"]
    
    subgraph Frontend["📱 Frontend Layer (Port 5173)"]
        App["React App<br/>Vite Build"]
        Redux["Redux Toolkit<br/>State Management"]
        Components["UI Components<br/>Tailwind CSS"]
        Charts["Charts<br/>Recharts"]
    end
    
    subgraph Network["🌉 Network Layer"]
        Nginx["Nginx Reverse Proxy<br/>SSL/TLS<br/>Rate Limiting"]
    end
    
    subgraph Backend["🔧 Backend Layer (Port 8000)"]
        FastAPI["FastAPI Application<br/>13 Endpoints"]
        Routers["API Routers<br/>Health, Stocks<br/>Predictions, Models"]
        Middleware["Middleware<br/>Logging, Error<br/>Handling"]
        Auth["Authentication<br/>JWT + bcrypt"]
    end
    
    subgraph ML["🤖 ML Engine"]
        Pipeline["Prediction Service<br/>Data Pipeline"]
        Preprocessor["Data Preprocessor<br/>Normalization"]
        FeatureEng["Feature Engineering<br/>20+ Indicators"]
        Models["ML Models<br/>5 Algorithms"]
    end
    
    subgraph DataLayer["💾 Data Layer"]
        DB["PostgreSQL<br/>9 Tables<br/>18 Indexes"]
        Cache["Redis Cache<br/>TTL-based<br/>Predictions"]
    end
    
    subgraph AsyncWorker["⚙️ Async Processing"]
        Celery["Celery Worker<br/>Task Queue"]
        Beat["Celery Beat<br/>Scheduler"]
    end
    
    subgraph External["🌍 External Services"]
        YFinance["yfinance<br/>Stock Data API<br/>Yahoo Finance"]
        Monitoring["Sentry<br/>Error Tracking"]
    end
    
    Client -->|HTTP/HTTPS| Nginx
    Nginx -->|Routes| Frontend
    Nginx -->|Routes| Backend
    
    Frontend --> App
    App --> Redux
    App --> Components
    App --> Charts
    Redux -->|API Calls| FastAPI
    
    FastAPI --> Routers
    FastAPI --> Middleware
    FastAPI --> Auth
    
    Routers -->|Orchestrates| Pipeline
    Pipeline --> Preprocessor
    Preprocessor --> FeatureEng
    FeatureEng --> Models
    
    Models -->|Read/Write| DB
    Models -->|Cache| Cache
    Routers -->|Read/Write| DB
    Auth -->|Read/Write| DB
    
    FastAPI -->|Queue| Celery
    Celery -->|Execute| Pipeline
    Celery -->|Cache| Cache
    Beat -->|Schedule| Celery
    
    Pipeline -->|Fetch Data| YFinance
    FastAPI -->|Log Errors| Monitoring
    Celery -->|Log Errors| Monitoring
    
    style Client fill:#e1f5ff
    style Frontend fill:#fff9e6
    style Nginx fill:#f3e5f5
    style Backend fill:#e8f5e9
    style ML fill:#fce4ec
    style DataLayer fill:#f1f8e9
    style AsyncWorker fill:#e0f2f1
    style External fill:#ffe0b2
```

---

## High-Level Data Flow {#high-level-data-flow}

```mermaid
graph LR
    User["👤 User"]
    
    subgraph Request["1️⃣ REQUEST PHASE"]
        A["User clicks<br/>Add Stock / Run Prediction"]
        B["Redux dispatches<br/>action"]
        C["Axios sends<br/>HTTP request"]
    end
    
    subgraph API["2️⃣ API PROCESSING"]
        D["FastAPI receives<br/>request"]
        E["Middleware<br/>validates"]
        F["Route handler<br/>processes"]
    end
    
    subgraph Database["3️⃣ DATABASE"]
        G["SQLAlchemy<br/>query"]
        H["PostgreSQL<br/>stores/retrieves"]
    end
    
    subgraph MLProcessing["4️⃣ ML PROCESSING"]
        I["Celery queue<br/>task"]
        J["Data preprocessing<br/>& normalization"]
        K["Feature engineering<br/>20+ indicators"]
        L["Model prediction<br/>5 algorithms"]
    end
    
    subgraph Caching["5️⃣ CACHING"]
        M["Redis cache<br/>result"]
        N["TTL expiration"]
    end
    
    subgraph Response["6️⃣ RESPONSE"]
        O["Return prediction<br/>result"]
        P["Redux update<br/>state"]
        Q["UI re-render<br/>chart + metrics"]
    end
    
    User --> A
    A --> B
    B --> C
    
    C --> D
    D --> E
    E --> F
    
    F -->|Read| G
    G --> H
    H -->|Data| G
    
    F -->|Queue| I
    I --> J
    J --> K
    K --> L
    L -->|Store| H
    
    L --> M
    M -->|Set TTL| N
    N -->|Expire| M
    
    L --> O
    O --> P
    P --> Q
    
    style Request fill:#fff3e0
    style API fill:#e3f2fd
    style Database fill:#f3e5f5
    style MLProcessing fill:#fce4ec
    style Caching fill:#e0f2f1
    style Response fill:#c8e6c9
```

---

## Component Interaction Diagram {#component-interaction}

```mermaid
graph TB
    subgraph User["👥 User Layer"]
        UI["React UI<br/>TypeScript"]
    end
    
    subgraph Presentation["🎨 Presentation Layer"]
        Pages["Pages<br/>Dashboard, Predictions<br/>Models, Watchlist"]
        Components["Components<br/>Header, Sidebar<br/>Charts, Cards"]
        Hooks["Custom Hooks<br/>useRedux, useAsync<br/>useLocalStorage"]
    end
    
    subgraph State["🔄 State Management"]
        Redux["Redux Store"]
        StocksSlice["Stocks Slice"]
        PredictionsSlice["Predictions Slice"]
        ModelsSlice["Models Slice"]
        UISlice["UI Slice"]
        AuthSlice["Auth Slice"]
    end
    
    subgraph Communication["📡 Communication Layer"]
        APIClient["Axios Client"]
        JWTInterceptor["JWT Interceptor"]
        ErrorHandler["Error Handler"]
    end
    
    subgraph Backend["🔧 Backend Layer"]
        MainApp["FastAPI App"]
        HealthRouter["Health Router"]
        StocksRouter["Stocks Router"]
        PredictionsRouter["Predictions Router"]
        ModelsRouter["Models Router"]
        AuthRouter["Auth Router"]
    end
    
    subgraph Services["🛠️ Services Layer"]
        PredictionService["Prediction Service<br/>Orchestration"]
        AuthService["Auth Service<br/>JWT + Password"]
        DataService["Data Service<br/>yfinance"]
    end
    
    subgraph MLCore["🤖 ML Core"]
        BaseModel["Base Model<br/>Interface"]
        LinearReg["Linear Regression"]
        RandomForest["Random Forest"]
        ARIMA["ARIMA"]
        XGBoost["XGBoost"]
        LSTM["LSTM"]
        ModelRegistry["Model Registry<br/>Persistence"]
    end
    
    subgraph Pipeline["⚡ Data Pipeline"]
        Preprocessor["Data Preprocessor"]
        FeatureEng["Feature Engineering<br/>20+ Indicators"]
        Normalizer["Normalizer"]
    end
    
    subgraph Persistence["💾 Persistence Layer"]
        ORM["SQLAlchemy ORM"]
        Schemas["Pydantic Schemas<br/>10 Models"]
    end
    
    subgraph Data["🗄️ Data Layer"]
        PostgreSQL["PostgreSQL"]
        Redis["Redis"]
        FileSystem["File System<br/>Model Weights"]
    end
    
    UI --> Pages
    Pages --> Components
    Components --> Hooks
    
    Hooks -->|Dispatch| Redux
    Redux --> StocksSlice
    Redux --> PredictionsSlice
    Redux --> ModelsSlice
    Redux --> UISlice
    Redux --> AuthSlice
    
    Hooks -->|useSelector| Redux
    
    Pages --> APIClient
    Components --> APIClient
    
    APIClient --> JWTInterceptor
    JWTInterceptor --> ErrorHandler
    ErrorHandler --> MainApp
    
    MainApp --> HealthRouter
    MainApp --> StocksRouter
    MainApp --> PredictionsRouter
    MainApp --> ModelsRouter
    MainApp --> AuthRouter
    
    StocksRouter --> DataService
    PredictionsRouter --> PredictionService
    ModelsRouter --> ModelRegistry
    AuthRouter --> AuthService
    
    PredictionService --> Pipeline
    Pipeline --> Preprocessor
    Pipeline --> FeatureEng
    Pipeline --> Normalizer
    
    Normalizer --> BaseModel
    BaseModel --> LinearReg
    BaseModel --> RandomForest
    BaseModel --> ARIMA
    BaseModel --> XGBoost
    BaseModel --> LSTM
    
    LinearReg --> ModelRegistry
    RandomForest --> ModelRegistry
    ARIMA --> ModelRegistry
    XGBoost --> ModelRegistry
    LSTM --> ModelRegistry
    
    PredictionService --> ORM
    AuthService --> ORM
    DataService --> ORM
    
    ORM --> Schemas
    Schemas --> PostgreSQL
    Schemas --> Redis
    
    ModelRegistry --> FileSystem
    
    style User fill:#e3f2fd
    style Presentation fill:#fff9e6
    style State fill:#f3e5f5
    style Communication fill:#ffe0b2
    style Backend fill:#e8f5e9
    style Services fill:#fff3e0
    style MLCore fill:#fce4ec
    style Pipeline fill:#f1f8e9
    style Persistence fill:#c8e6c9
    style Data fill:#b2dfdb
```

---

## ML Pipeline Flow {#ml-pipeline-flow}

```mermaid
graph TD
    Start["🟢 Start Prediction<br/>User submits form"]
    
    A["📥 Input Parameters<br/>Ticker, Train Window<br/>Forecast Horizon, Models"]
    B["🔐 Validate Input<br/>Check ticker exists<br/>Validate date ranges"]
    
    C["📊 Fetch Data<br/>yfinance API<br/>Get Historical OHLCV"]
    D["✂️ Split Data<br/>Training Period<br/>Validation Check"]
    
    E["🧹 Data Preprocessing<br/>Handle missing values<br/>Remove outliers<br/>Handle gaps"]
    F["📈 Feature Engineering<br/>Moving Averages<br/>RSI, MACD, Bollinger Bands<br/>20+ Technical Indicators"]
    
    G["📏 Normalize Data<br/>StandardScaler<br/>Save scaling params"]
    
    subgraph Training["🔄 Model Training"]
        H1["Linear Regression<br/>fit(X_train, y_train)"]
        H2["Random Forest<br/>100 trees, max_depth=20"]
        H3["ARIMA<br/>Auto ARIMA selection"]
        H4["XGBoost<br/>100 estimators<br/>Early stopping"]
        H5["LSTM<br/>TensorFlow<br/>MC Dropout"]
    end
    
    I["📊 Generate Predictions<br/>For Forecast Period<br/>30 days ahead"]
    
    subgraph Uncertainty["📉 Uncertainty Estimation"]
        J1["95% Confidence Intervals<br/>Linear Reg: std-based<br/>RF: tree spread<br/>ARIMA: statistical CI<br/>XGBoost: residual std<br/>LSTM: MC Dropout samples"]
    end
    
    K["📋 Evaluate Models<br/>MSE, MAE, RMSE<br/>MAPE, R², Dir. Accuracy"]
    L["🏆 Rank Models<br/>Sort by MAPE<br/>Store metrics"]
    
    M["💾 Denormalize Predictions<br/>Inverse scaling<br/>Back to actual prices"]
    
    N["💾 Store Results<br/>PostgreSQL<br/>predictions table<br/>model_evaluations table"]
    
    O["⚡ Cache Results<br/>Redis TTL<br/>24 hours"]
    
    End["✅ Return Response<br/>Predictions + CI<br/>Model Rankings<br/>Metrics"]
    
    Start --> A
    A --> B
    B -->|Valid| C
    B -->|Invalid| End
    
    C --> D
    D --> E
    E --> F
    F --> G
    
    G --> H1
    G --> H2
    G --> H3
    G --> H4
    G --> H5
    
    H1 --> I
    H2 --> I
    H3 --> I
    H4 --> I
    H5 --> I
    
    I --> J1
    
    J1 --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> End
    
    style Start fill:#c8e6c9
    style Training fill:#fce4ec
    style Uncertainty fill:#b3e5fc
    style End fill:#c8e6c9
```

---

## API Endpoint Architecture {#api-endpoint-architecture}

```mermaid
graph TB
    Client["🌐 Client<br/>React Frontend"]
    
    subgraph Health["💚 HEALTH CHECK<br/>GET /api/health"]
        H1["Returns app status<br/>version, timestamp"]
    end
    
    subgraph Stocks["📈 STOCKS ENDPOINTS"]
        S1["GET /stocks<br/>List all stocks"]
        S2["POST /stocks<br/>Add new stock"]
        S3["GET /stocks/{ticker}<br/>Get stock details"]
        S4["GET /stocks/{ticker}/prices<br/>Historical prices"]
    end
    
    subgraph Predictions["🔮 PREDICTIONS ENDPOINTS"]
        P1["POST /predictions/run<br/>Submit prediction job<br/>Returns: job_id, status=queued"]
        P2["GET /predictions/{id}<br/>Poll prediction status<br/>Returns: results when ready"]
        P3["GET /predictions<br/>List all predictions<br/>Paginated results"]
    end
    
    subgraph Models["🤖 MODELS ENDPOINTS"]
        M1["GET /models<br/>List trained models<br/>Show versions, status"]
        M2["GET /models/comparison<br/>Compare models by ticker<br/>Rankings by MAPE"]
        M3["GET /models/{name}/metrics<br/>Detailed metrics<br/>for specific model"]
    end
    
    subgraph Auth["🔐 AUTH ENDPOINTS"]
        A1["POST /auth/signup<br/>Create new user"]
        A2["POST /auth/login<br/>Authenticate user<br/>Returns: JWT token"]
        A3["POST /auth/refresh<br/>Refresh JWT token"]
        A4["POST /auth/logout<br/>Invalidate token"]
        A5["POST /auth/password-reset<br/>Reset password"]
    end
    
    subgraph Middleware["🛡️ MIDDLEWARE"]
        Auth_Middleware["Authentication<br/>Verify JWT<br/>401 if invalid"]
        Log_Middleware["Logging<br/>Request/Response<br/>JSON structured"]
        Error_Middleware["Error Handling<br/>Catch exceptions<br/>Return 500/400"]
    end
    
    subgraph Processing["⚙️ REQUEST PROCESSING"]
        Validation["Schema Validation<br/>Pydantic models"]
        Business_Logic["Business Logic<br/>Service layer"]
        Database_Ops["Database Operations<br/>SQLAlchemy ORM"]
    end
    
    Client -->|HTTP Request| Health
    Client -->|HTTP Request| Stocks
    Client -->|HTTP Request| Predictions
    Client -->|HTTP Request| Models
    Client -->|HTTP Request| Auth
    
    Health --> Middleware
    Stocks --> Middleware
    Predictions --> Middleware
    Models --> Middleware
    Auth --> Middleware
    
    Middleware --> Validation
    Validation --> Business_Logic
    Business_Logic --> Database_Ops
    
    Database_Ops -->|Response| Client
    
    H1 -->|Response| Client
    S1 -->|Response| Client
    S2 -->|Response| Client
    S3 -->|Response| Client
    S4 -->|Response| Client
    
    P1 -->|Response| Client
    P2 -->|Response| Client
    P3 -->|Response| Client
    
    M1 -->|Response| Client
    M2 -->|Response| Client
    M3 -->|Response| Client
    
    A1 -->|Response| Client
    A2 -->|Response| Client
    A3 -->|Response| Client
    A4 -->|Response| Client
    A5 -->|Response| Client
    
    style Health fill:#c8e6c9
    style Stocks fill:#e3f2fd
    style Predictions fill:#fff3e0
    style Models fill:#fce4ec
    style Auth fill:#ffe0b2
    style Middleware fill:#f3e5f5
    style Processing fill:#e8f5e9
```

---

## Database Schema Relationships {#database-schema}

```mermaid
erDiagram
    USERS ||--o{ STOCKS : watchlist
    USERS ||--o{ PREDICTIONS : creates
    USERS ||--o{ AUDIT_LOG : logs
    STOCKS ||--o{ STOCK_PRICES : has
    STOCKS ||--o{ PREDICTIONS : predicts
    PREDICTIONS ||--o{ MODEL_EVALUATIONS : evaluates
    MODELS ||--o{ MODEL_EVALUATIONS : evaluated_by

    USERS {
        uuid user_id PK
        string username UK
        string email UK
        string password_hash
        timestamp created_at
        timestamp updated_at
        boolean is_active
    }

    STOCKS {
        uuid stock_id PK
        string ticker UK
        string company_name
        string sector
        string industry
        timestamp created_at
        timestamp updated_at
    }

    STOCK_PRICES {
        uuid price_id PK
        uuid stock_id FK
        date price_date UK
        decimal open_price
        decimal high_price
        decimal low_price
        decimal close_price
        bigint volume
        timestamp created_at
        timestamp updated_at
    }

    PREDICTIONS {
        uuid prediction_id PK
        uuid user_id FK
        uuid stock_id FK
        integer train_window
        integer forecast_horizon
        string status
        jsonb prediction_data
        jsonb confidence_intervals
        timestamp created_at
        timestamp completed_at
        timestamp updated_at
    }

    MODELS {
        uuid model_id PK
        string model_name UK
        string model_type
        string version
        string status
        timestamp created_at
        timestamp updated_at
    }

    MODEL_EVALUATIONS {
        uuid eval_id PK
        uuid model_id FK
        uuid prediction_id FK
        string ticker
        decimal mape
        decimal r_squared
        decimal rmse
        decimal mae
        decimal directional_accuracy
        timestamp created_at
    }

    AUDIT_LOG {
        uuid log_id PK
        uuid user_id FK
        string action
        jsonb details
        timestamp created_at
    }
```

---

## User Authentication Flow {#user-authentication-flow}

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🎨 Frontend
    participant Backend as 🔧 Backend
    participant Database as 💾 Database
    participant JWT as 🔐 JWT Manager

    User->>Frontend: Enter email/password
    Frontend->>Frontend: Validate input
    Frontend->>Backend: POST /auth/signup or /auth/login
    
    alt Signup
        Backend->>Database: Check email exists
        alt Email exists
            Backend->>Frontend: 400 Email already registered
        else
            Backend->>Backend: Hash password with bcrypt
            Backend->>Database: Create user record
            Backend->>JWT: Generate JWT token
            Backend->>Frontend: 201 Token + User data
        end
    else Login
        Backend->>Database: Get user by email
        alt User found
            Backend->>Backend: Verify password hash
            alt Password correct
                Backend->>JWT: Generate JWT token<br/>(expires in 24h)
                Backend->>Frontend: 200 Token + User data
            else Password incorrect
                Backend->>Frontend: 401 Invalid credentials
            end
        else User not found
            Backend->>Frontend: 401 Invalid credentials
        end
    end

    Frontend->>Frontend: Save token to localStorage
    Frontend->>Frontend: Set Redux auth state
    
    User->>Frontend: Make authenticated request<br/>(e.g., POST /predictions/run)
    Frontend->>Frontend: Attach JWT to header<br/>Authorization: Bearer {token}
    Frontend->>Backend: HTTP request with JWT
    
    Backend->>Backend: Extract JWT from header
    Backend->>JWT: Verify signature & expiration
    
    alt Token valid
        Backend->>Backend: Decode user_id from token
        Backend->>Database: Get user by user_id
        Backend->>Backend: Process request
        Backend->>Frontend: 200 Success response
    else Token invalid/expired
        Backend->>Frontend: 401 Unauthorized
        Frontend->>Frontend: Clear token from localStorage
        Frontend->>User: Redirect to login
    end

    User->>Frontend: Click logout
    Frontend->>Frontend: Clear token from localStorage
    Frontend->>Frontend: Clear Redux auth state
    Frontend->>User: Redirect to login page
```

---

## Real-Time Prediction Workflow {#real-time-prediction-workflow}

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🎨 Frontend<br/>React + Redux
    participant Backend as 🔧 Backend<br/>FastAPI
    participant Queue as ⚡ Celery Queue
    participant Worker as 🤖 ML Worker<br/>Celery Worker
    participant DB as 💾 Database<br/>PostgreSQL
    participant Cache as 💾 Cache<br/>Redis

    User->>Frontend: Fill prediction form<br/>Ticker, train_window, horizon, models
    Frontend->>Frontend: Validate form inputs
    Frontend->>Frontend: Redux dispatch<br/>setPredictionLoading(true)
    Frontend->>Backend: POST /predictions/run<br/>prediction_request
    
    Backend->>Backend: Validate input parameters
    Backend->>DB: Create prediction record<br/>status='queued'
    Backend->>Frontend: 202 Accepted<br/>{ prediction_id, status: 'queued' }
    Frontend->>Frontend: Redux update<br/>currentPrediction.id
    Frontend->>Frontend: Start polling<br/>interval=2 seconds
    
    Backend->>Queue: Push task to Celery<br/>run_prediction_task(prediction_id)
    Queue->>Worker: Task assigned to worker
    Worker->>DB: Load prediction record<br/>status='queued' → 'processing'
    
    Worker->>Worker: Fetch stock data (yfinance)
    Worker->>Worker: Preprocess data<br/>handle missing values, outliers
    Worker->>Worker: Feature engineering<br/>20+ technical indicators
    Worker->>Worker: Normalize features
    
    par Train 5 Models in Sequence
        Worker->>Worker: Train Linear Regression
        Worker->>Worker: Train Random Forest
        Worker->>Worker: Train ARIMA
        Worker->>Worker: Train XGBoost
        Worker->>Worker: Train LSTM
    end
    
    Worker->>Worker: Generate predictions<br/>for 30-day forecast
    Worker->>Worker: Calculate 95% CI<br/>for each model
    Worker->>Worker: Evaluate models<br/>MSE, MAE, RMSE, MAPE, R², Dir. Accuracy
    Worker->>Worker: Rank models by MAPE
    
    Worker->>DB: Store predictions<br/>forecast values + CI
    Worker->>DB: Store model evaluations<br/>metrics + rankings
    Worker->>DB: Update prediction record<br/>status='completed'
    Worker->>Cache: Cache results<br/>TTL=24 hours
    
    loop Frontend Polling (2s interval)
        Frontend->>Backend: GET /predictions/{prediction_id}
        alt Status = 'processing'
            Backend->>DB: Query prediction record
            Backend->>Frontend: 200 { status: 'processing' }
            Frontend->>Frontend: Show spinner "Running..."
        else Status = 'completed'
            Backend->>DB: Query predictions + evaluations
            Backend->>Cache: Check cache first
            Backend->>Frontend: 200 { status: 'completed', predictions, metrics }
            Frontend->>Frontend: Stop polling
            Frontend->>Frontend: Redux update<br/>predictionResults = data
        else Status = 'failed'
            Backend->>Frontend: 200 { status: 'failed', error_message }
            Frontend->>Frontend: Stop polling
            Frontend->>Frontend: Show error alert
        end
    end
    
    Frontend->>Frontend: Redux update<br/>setPredictionLoading(false)
    Frontend->>Frontend: Render prediction chart<br/>with confidence intervals
    Frontend->>Frontend: Render model comparison<br/>ranking table
    User->>Frontend: View results & metrics
```

---

## Frontend Component Architecture {#frontend-component-architecture}

```mermaid
graph TB
    subgraph App["App.tsx<br/>Root Component"]
        Router["BrowserRouter"]
        Provider["Redux Provider"]
        Routes["Route Configuration"]
    end
    
    subgraph Layout["Layout Components"]
        Header["Header.tsx<br/>Navigation + User Menu"]
        Sidebar["Sidebar.tsx<br/>Route Navigation"]
    end
    
    subgraph Pages["Page Components"]
        Dashboard["Dashboard.tsx<br/>4 Stats Cards<br/>Stock Grid<br/>30-day Chart"]
        PredictionsPage["PredictionsPage.tsx<br/>Prediction Form<br/>Status Polling<br/>Results Chart"]
        ModelsPage["ModelsPage.tsx<br/>Model Rankings<br/>Metrics Table<br/>Scatter Plot"]
        WatchlistPage["WatchlistPage.tsx<br/>Watchlist Grid<br/>Add/Remove Stocks<br/>Sort/Filter"]
        SettingsPage["SettingsPage.tsx<br/>User Settings<br/>Preferences"]
        AuthPages["Auth Pages<br/>LoginPage<br/>SignupPage<br/>ResetPasswordPage"]
        AdminDashboard["AdminDashboard.tsx<br/>System Metrics<br/>Logs<br/>Management"]
    end
    
    subgraph Components["Reusable Components"]
        UI["UI.tsx<br/>Card, Button, Badge<br/>Loading, Alert, Input"]
        Charts["PredictionChart.tsx<br/>AreaChart with CI Bands<br/>Responsive"]
        Comparison["ModelComparison.tsx<br/>Rankings Table<br/>Scatter Plot"]
    end
    
    subgraph State["Redux State Management"]
        Store["Redux Store<br/>RootState"]
        StocksSlice["Stocks Slice<br/>state: Stock[]<br/>selectedStock"]
        PredictionsSlice["Predictions Slice<br/>state: Prediction[]<br/>currentPrediction"]
        ModelsSlice["Models Slice<br/>state: Model[]<br/>comparison"]
        UISlice["UI Slice<br/>state: theme, sidebarOpen<br/>notifications"]
        AuthSlice["Auth Slice<br/>state: user, token<br/>isAuthenticated"]
    end
    
    subgraph Hooks["Custom Hooks"]
        UseRedux["useRedux<br/>Typed useDispatch<br/>Typed useSelector"]
        UseAsync["useAsync<br/>Generic async state<br/>loading, error, data"]
        UseLocalStorage["useLocalStorage<br/>Persist state<br/>in browser"]
        UseDebounce["useDebounce<br/>Debounce input<br/>500ms delay"]
    end
    
    subgraph Services["Services & API"]
        APIClient["api.ts<br/>Axios instance<br/>baseURL=/api"]
        JWTInterceptor["JWT Interceptor<br/>Add token to headers<br/>401 auto-logout"]
        Formatters["formatters.ts<br/>formatPrice<br/>formatPercent<br/>formatDate"]
    end
    
    subgraph API["Backend API Calls"]
        Health["GET /health"]
        Stocks["GET/POST /stocks"]
        Prices["GET /stocks/{ticker}/prices"]
        Predictions["POST /predictions/run<br/>GET /predictions/{id}"]
        Models["GET /models<br/>GET /models/comparison"]
        Auth["POST /auth/login<br/>POST /auth/signup"]
    end
    
    App --> Router
    App --> Provider
    App --> Routes
    
    Router --> Layout
    Router --> Pages
    
    Pages --> Components
    Pages --> Hooks
    Pages --> Services
    
    Provider --> Store
    Store --> StocksSlice
    Store --> PredictionsSlice
    Store --> ModelsSlice
    Store --> UISlice
    Store --> AuthSlice
    
    Hooks --> Store
    Services --> APIClient
    APIClient --> JWTInterceptor
    JWTInterceptor --> Auth
    JWTInterceptor --> Stocks
    JWTInterceptor --> Prices
    JWTInterceptor --> Predictions
    JWTInterceptor --> Models
    
    Services --> Formatters
    
    style App fill:#fff9e6
    style Layout fill:#f3e5f5
    style Pages fill:#e3f2fd
    style Components fill:#fff3e0
    style State fill:#f1f8e9
    style Hooks fill:#e0f2f1
    style Services fill:#fce4ec
    style API fill:#e8f5e9
```

---

## Deployment Architecture {#deployment-architecture}

```mermaid
graph TB
    subgraph Development["🔧 DEVELOPMENT (docker-compose.yml)"]
        DevCompose["docker-compose up -d"]
        DevDB["PostgreSQL 13<br/>port 5432"]
        DevRedis["Redis 7<br/>port 6379"]
        DevBackend["Backend<br/>FastAPI<br/>port 8000"]
        DevCelery["Celery Worker<br/>& Beat"]
        DevFrontend["Frontend Dev Server<br/>Vite<br/>port 5173"]
    end
    
    subgraph Production["🚀 PRODUCTION (docker-compose.prod.yml)"]
        ProdLB["Load Balancer<br/>or Cloud LB"]
        ProdNginx["Nginx Reverse Proxy<br/>SSL/TLS<br/>Rate Limiting<br/>Gzip Compression"]
        ProdDB["PostgreSQL 13 RDS<br/>Multi-AZ<br/>Automated Backup"]
        ProdRedis["Redis ElastiCache<br/>Multi-AZ<br/>Persistence"]
        ProdBackend["Backend Replicas<br/>3-5 instances<br/>Load Balanced"]
        ProdCelery["Celery Workers<br/>4-8 workers<br/>Distributed Queue"]
        ProdBeat["Celery Beat<br/>Scheduled Tasks"]
        ProdFrontend["Frontend CDN<br/>CloudFront/CloudFlare<br/>Caching"]
    end
    
    subgraph CICD["🔄 CI/CD PIPELINE (GitHub Actions)"]
        Trigger["Trigger: Push/PR"]
        Test["Test<br/>pytest backend<br/>Jest frontend<br/>Cypress E2E"]
        Lint["Lint<br/>ESLint frontend<br/>pylint backend"]
        Security["Security Scan<br/>Trivy<br/>SAST"]
        Build["Build Docker Images<br/>backend:latest<br/>frontend:latest"]
        Registry["Push to Registry<br/>Docker Hub/ECR"]
        Deploy["Deploy to Production<br/>Stop old containers<br/>Start new containers<br/>Health check"]
    end
    
    subgraph Monitoring["📊 MONITORING & OBSERVABILITY"]
        Sentry["Sentry<br/>Error Tracking"]
        Logs["Structured Logs<br/>JSON format<br/>ELK Stack"]
        Metrics["Prometheus<br/>Node Exporter<br/>cAdvisor"]
        Dashboard["Grafana<br/>Dashboards"]
    end
    
    subgraph Backup["💾 BACKUP & RECOVERY"]
        DBBackup["PostgreSQL Backups<br/>Daily to S3<br/>7-day retention"]
        DBRestore["Restore Scripts<br/>Point-in-time<br/>recovery"]
        Monitoring2["Backup Monitoring<br/>CloudWatch<br/>Alerts"]
    end
    
    Development -->|docker-compose| DevCompose
    DevCompose --> DevDB
    DevCompose --> DevRedis
    DevCompose --> DevBackend
    DevCompose --> DevCelery
    DevCompose --> DevFrontend
    
    CICD -->|on commit| Trigger
    Trigger --> Test
    Test --> Lint
    Lint --> Security
    Security --> Build
    Build --> Registry
    Registry --> Deploy
    
    Deploy -->|Deploy to| Production
    Production --> ProdLB
    ProdLB --> ProdNginx
    ProdNginx --> ProdBackend
    ProdNginx --> ProdFrontend
    ProdBackend --> ProdDB
    ProdBackend --> ProdRedis
    ProdBackend --> ProdCelery
    ProdCelery --> ProdBeat
    
    ProdBackend --> Monitoring
    ProdCelery --> Monitoring
    Monitoring --> Sentry
    Monitoring --> Logs
    Monitoring --> Metrics
    Metrics --> Dashboard
    
    ProdDB --> Backup
    Backup --> DBBackup
    DBBackup --> DBRestore
    DBRestore --> Monitoring2
    
    style Development fill:#e8f5e9
    style Production fill:#fce4ec
    style CICD fill:#fff3e0
    style Monitoring fill:#e3f2fd
    style Backup fill:#f1f8e9
```

---

## Model Training & Evaluation Pipeline {#model-training-evaluation}

```mermaid
graph LR
    Start["🟢 START<br/>train_models.py"]
    
    A["Load Historical Data<br/>1 year of OHLCV<br/>from yfinance"]
    B["Preprocess<br/>Missing values<br/>Outliers"]
    C["Feature Engineering<br/>20+ indicators<br/>Normalize"]
    
    subgraph Training["TRAIN 5 MODELS"]
        T1["Linear Regression<br/>fit(X, y)<br/>6 metrics"]
        T2["Random Forest<br/>100 trees<br/>max_depth=20"]
        T3["ARIMA<br/>Auto order selection<br/>Statistical model"]
        T4["XGBoost<br/>100 estimators<br/>Early stopping"]
        T5["LSTM<br/>TensorFlow/Keras<br/>MC Dropout"]
    end
    
    D["Evaluate on Test Set<br/>70-30 split"]
    
    subgraph Metrics["CALCULATE METRICS"]
        E1["MSE: Mean Squared Error"]
        E2["MAE: Mean Absolute Error"]
        E3["RMSE: Root Mean Squared Error"]
        E4["MAPE: Mean Absolute % Error"]
        E5["R²: Coefficient of Determination"]
        E6["Dir. Accuracy: Direction Correctness"]
    end
    
    F["Confidence Intervals<br/>95% CI for each model"]
    
    G["Model Registry<br/>Save to disk<br/>.pkl, .h5, .joblib"]
    
    H["Store Metrics<br/>PostgreSQL<br/>model_evaluations"]
    
    I["Rank Models<br/>Sort by MAPE"]
    
    J["Generate Report<br/>Performance summary<br/>Best model: X"]
    
    End["✅ COMPLETE<br/>Ready for predictions"]
    
    Start --> A
    A --> B
    B --> C
    C --> T1
    C --> T2
    C --> T3
    C --> T4
    C --> T5
    
    T1 --> D
    T2 --> D
    T3 --> D
    T4 --> D
    T5 --> D
    
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    D --> E5
    D --> E6
    
    E1 --> F
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> End
    
    style Start fill:#c8e6c9
    style Training fill:#fce4ec
    style Metrics fill:#b3e5fc
    style End fill:#c8e6c9
```

---

## Cache & Queue Architecture {#cache-queue-architecture}

```mermaid
graph TB
    subgraph Request["📨 INCOMING REQUEST"]
        A["POST /predictions/run<br/>or other long task"]
    end
    
    subgraph CacheLayer["💾 CACHE LAYER (Redis)"]
        C1["Check Cache<br/>key: prediction:{params_hash}"]
        C2["Cache Hit<br/>Return cached result<br/>TTL: 24 hours"]
        C3["Cache Miss<br/>Proceed to queue"]
    end
    
    subgraph QueueLayer["⚡ QUEUE LAYER (Celery + Redis)"]
        Q1["Enqueue Task<br/>Redis FIFO queue"]
        Q2["Task Status<br/>PENDING → STARTED"]
        Q3["Worker Pick-up<br/>from queue"]
    end
    
    subgraph WorkerPool["🤖 WORKER POOL"]
        W1["Worker 1<br/>Running task"]
        W2["Worker 2<br/>Running task"]
        W3["Worker 3<br/>Waiting"]
        W4["Worker 4<br/>Waiting"]
    end
    
    subgraph Processing["⚙️ PROCESSING"]
        P["Execute Task<br/>Data fetch<br/>Preprocessing<br/>Model training<br/>Evaluation"]
    end
    
    subgraph Result["📊 RESULT STORAGE"]
        R1["Store in PostgreSQL<br/>predictions table<br/>model_evaluations table"]
        R2["Store in Cache<br/>Redis key<br/>with TTL"]
    end
    
    subgraph Response["📨 RESPONSE"]
        Polling["Frontend Polling<br/>GET /predictions/{id}<br/>2 sec interval"]
        StatusCheck["Check Status<br/>PENDING → STARTED → SUCCESS/FAILURE"]
        ReturnResult["Return Result<br/>When status=SUCCESS"]
    end
    
    Request --> C1
    C1 -->|Cache Hit| C2
    C2 -->|Return| Response
    
    C1 -->|Cache Miss| C3
    C3 --> Q1
    Q1 --> Q2
    Q2 --> Q3
    Q3 --> W1
    Q3 --> W2
    Q3 --> W3
    Q3 --> W4
    
    W1 --> P
    W2 --> P
    P --> R1
    P --> R2
    
    Response --> Polling
    Polling --> StatusCheck
    StatusCheck -->|Not Ready| Polling
    StatusCheck -->|Ready| ReturnResult
    
    style Request fill:#fff3e0
    style CacheLayer fill:#e0f2f1
    style QueueLayer fill:#fff9e6
    style WorkerPool fill:#fce4ec
    style Processing fill:#f1f8e9
    style Result fill:#e3f2fd
    style Response fill:#c8e6c9
```

---

## Integration Points Summary {#integration-summary}

```mermaid
graph TB
    subgraph External["🌍 EXTERNAL SYSTEMS"]
        YFinance["yfinance<br/>Stock Data<br/>Free API"]
        GitHub["GitHub<br/>Source Control<br/>Actions CI/CD"]
        Docker["Docker Hub<br/>Container Registry"]
        Sentry["Sentry<br/>Error Tracking"]
    end
    
    subgraph FrontendInt["📱 FRONTEND"]
        React["React 18<br/>TypeScript"]
        Redux["Redux Toolkit"]
        Tailwind["Tailwind CSS"]
    end
    
    subgraph BackendInt["🔧 BACKEND"]
        FastAPI["FastAPI"]
        Auth["JWT Auth"]
        Database["PostgreSQL<br/>Redis"]
    end
    
    subgraph MLInt["🤖 ML LAYER"]
        Models["5 ML Models"]
        Celery["Celery"]
        Pipeline["Data Pipeline"]
    end
    
    YFinance -->|Data| Pipeline
    Pipeline -->|Train| Models
    Models -->|Metrics| Database
    
    GitHub -->|CI/CD| Docker
    Docker -->|Deploy| BackendInt
    Docker -->|Deploy| FrontendInt
    
    FrontendInt -->|HTTP/HTTPS| Auth
    Auth -->|Verify| Database
    
    BackendInt -->|Queue| Celery
    Celery -->|Execute| Pipeline
    
    BackendInt -->|Logs| Sentry
    Celery -->|Logs| Sentry
    
    FrontendInt -->|Fetch| Models
    FrontendInt -->|Store| Redux
    
    style External fill:#ffe0b2
    style FrontendInt fill:#fff9e6
    style BackendInt fill:#e8f5e9
    style MLInt fill:#fce4ec
```

---

## Data Model Relationships {#data-model-relationships}

```mermaid
graph LR
    U["User<br/>username<br/>email<br/>password_hash"]
    
    S["Stock<br/>ticker<br/>company_name<br/>sector"]
    
    SP["StockPrice<br/>date<br/>open/high/low/close<br/>volume"]
    
    P["Prediction<br/>train_window<br/>forecast_horizon<br/>status<br/>prediction_data"]
    
    M["Model<br/>name<br/>type<br/>version"]
    
    ME["ModelEvaluation<br/>MAPE<br/>R²<br/>RMSE<br/>MAE<br/>Dir. Accuracy"]
    
    AL["AuditLog<br/>action<br/>details<br/>timestamp"]
    
    U -->|watchlist| S
    U -->|creates| P
    U -->|logs| AL
    
    S -->|has prices| SP
    S -->|predicts| P
    
    P -->|evaluates| ME
    M -->|evaluated_by| ME
    
    U -->|owns| P
    
    style U fill:#e3f2fd
    style S fill:#f3e5f5
    style SP fill:#fff9e6
    style P fill:#fff3e0
    style M fill:#fce4ec
    style ME fill:#c8e6c9
    style AL fill:#f1f8e9
```

---

## Technology Stack Relationship {#tech-stack}

```mermaid
graph TB
    subgraph Frontend["🎨 FRONTEND LAYER"]
        FR["React 18.2.0<br/>TypeScript 5.3.3<br/>Vite 5.0.8"]
        FRM["Redux Toolkit 1.9.7<br/>5 Slices<br/>Type-safe"]
        FCS["Tailwind CSS 3.3.6<br/>Dark Mode<br/>Responsive"]
        FUI["Recharts 2.10.3<br/>5 Chart Types<br/>Responsive"]
        FLI["Axios 1.6.2<br/>React Router 6.17.0<br/>JWT Interceptor"]
    end
    
    subgraph Backend["🔧 BACKEND LAYER"]
        BS["FastAPI 0.104.1<br/>13 Endpoints<br/>Async"]
        BSU["Uvicorn 0.24.0<br/>ASGI Server<br/>Port 8000"]
        BDB["SQLAlchemy 2.0.23<br/>9 ORM Models<br/>Type-safe"]
        BVA["Pydantic 2.5.0<br/>10 Schemas<br/>Validation"]
        BEX["PostgreSQL 13<br/>9 Tables<br/>18 Indexes"]
    end
    
    subgraph ML["🤖 ML LAYER"]
        MM["TensorFlow 2.16.0<br/>Keras 3.0.5<br/>LSTM Model"]
        ML1["scikit-learn 1.3.2<br/>Linear Regression<br/>Random Forest"]
        ML2["XGBoost 2.0.3<br/>statsmodels 0.14.0<br/>ARIMA"]
        MP["yfinance 0.2.32<br/>pandas 2.1.3<br/>NumPy 1.26.2"]
    end
    
    subgraph Async["⚙️ ASYNC LAYER"]
        CB["Celery 5.3.4<br/>Task Queue<br/>Distributed"]
        CR["Redis 7<br/>Broker<br/>Cache<br/>TTL"]
    end
    
    subgraph DevOps["🚀 DEVOPS LAYER"]
        DC["Docker & Compose<br/>Multi-stage<br/>Health checks"]
        NX["Nginx<br/>Reverse Proxy<br/>SSL/TLS"]
        GH["GitHub Actions<br/>CI/CD<br/>Automated tests"]
    end
    
    subgraph Monitoring["📊 MONITORING"]
        SE["Sentry<br/>Error Tracking"]
        LOG["Structured Logging<br/>JSON format"]
    end
    
    FR --> FRM
    FRM --> FCS
    FCS --> FUI
    FCS --> FLI
    
    BS --> BSU
    BS --> BDB
    BS --> BVA
    BVA --> BDB
    BDB --> BEX
    
    MM --> MP
    ML1 --> MP
    ML2 --> MP
    
    BS --> CB
    CB --> CR
    BEX --> CR
    
    DC --> NX
    GH --> DC
    
    BS --> SE
    CB --> SE
    BS --> LOG
    CB --> LOG
    
    BS --> MM
    BS --> ML1
    BS --> ML2
    
    FR -->|HTTP/HTTPS| NX
    NX --> BS
    
    style Frontend fill:#fff9e6
    style Backend fill:#e8f5e9
    style ML fill:#fce4ec
    style Async fill:#e0f2f1
    style DevOps fill:#f3e5f5
    style Monitoring fill:#e3f2fd
```

---

## Request-Response Cycle {#request-response-cycle}

```mermaid
sequenceDiagram
    participant User as 👤 User<br/>Browser
    participant FE as 🎨 Frontend<br/>React/Redux
    participant Nginx as 🌉 Nginx<br/>Proxy
    participant BE as 🔧 Backend<br/>FastAPI
    participant Cache as 💾 Cache<br/>Redis
    participant DB as 💾 Database<br/>PostgreSQL
    participant ML as 🤖 ML Worker<br/>Celery

    User->>FE: Click button<br/>Trigger action
    FE->>FE: Redux dispatch<br/>setLoading(true)
    FE->>Nginx: HTTP Request<br/>with JWT header
    Nginx->>BE: Route request<br/>verify SSL/TLS
    
    BE->>BE: Extract JWT<br/>Verify signature
    BE->>DB: Query user<br/>Verify auth
    
    alt Request is<br/>read-only
        BE->>Cache: Check cache<br/>by key
        alt Cache hit
            Cache->>BE: Return cached data
            BE->>Nginx: HTTP 200 Response
        else Cache miss
            BE->>DB: Query data
            DB->>BE: Return results
            BE->>Cache: Store in cache<br/>set TTL
            BE->>Nginx: HTTP 200 Response
        end
    else Request is<br/>long-running
        BE->>DB: Create job record<br/>status='queued'
        BE->>ML: Queue Celery task
        BE->>Nginx: HTTP 202 Accepted<br/>with job_id
        ML->>DB: Load job<br/>update status='processing'
        ML->>ML: Execute task<br/>data prep + model training
        ML->>DB: Store results
        ML->>Cache: Cache results<br/>TTL=24h
        ML->>DB: Update status='completed'
    end
    
    Nginx->>FE: HTTP Response
    FE->>FE: Update Redux state<br/>with response data
    FE->>FE: Re-render components
    User->>User: View results
```

---

## Summary Table

| Component | Technology | Purpose | Scale |
|-----------|-----------|---------|-------|
| **Frontend** | React 18 + TypeScript | User interface | 40+ files, 5000+ LOC |
| **Backend** | FastAPI + Uvicorn | REST API | 13 endpoints, 3000+ LOC |
| **Database** | PostgreSQL 13 | Data persistence | 9 tables, 18 indexes |
| **Cache** | Redis 7 | In-memory cache | Predictions, TTL=24h |
| **ML** | TensorFlow, scikit-learn | 5 ML models | Linear, RF, ARIMA, XGB, LSTM |
| **Task Queue** | Celery 5.3.4 | Async processing | Distributed workers |
| **API Proxy** | Nginx | Reverse proxy | SSL/TLS, rate limiting |
| **CI/CD** | GitHub Actions | Automated testing | Test, lint, build, deploy |
| **Monitoring** | Sentry | Error tracking | Centralized logging |
| **Container** | Docker Compose | Orchestration | 6 services (dev), 6 services (prod) |

---

## Architecture Highlights

### ✅ Scalability
- Stateless backend services (horizontal scaling)
- Distributed Celery workers
- Redis caching layer
- PostgreSQL connection pooling

### ✅ Reliability
- Async task queue for long operations
- Database transactions
- Error handling and logging
- Health check endpoints
- Automated backups

### ✅ Security
- JWT authentication
- Password hashing (bcrypt)
- CORS protection
- Rate limiting (Nginx)
- SSL/TLS encryption
- Input validation (Pydantic)

### ✅ Performance
- Redis caching (24h TTL)
- Database indexing (18 indexes)
- Async request processing
- Frontend code splitting (Vite)
- CDN-ready (static assets)

### ✅ Maintainability
- Modular architecture (layers)
- Type safety (TypeScript, Pydantic)
- Comprehensive logging
- API documentation (Swagger)
- Configuration management (.env)

### ✅ Monitoring
- Sentry error tracking
- Structured JSON logging
- Performance metrics
- Health check endpoints
- Admin dashboard

---

**Last Updated:** 2026-08-03  
**Diagrams:** 12+ Mermaid diagrams  
**Coverage:** Complete end-to-end architecture  
**Reference:** See [HLD.md](HLD.md) for detailed descriptions
