# Frontend - React + TypeScript + Vite

## Installation

```bash
# Install dependencies
cd frontend
npm install

# Start development server
npm run dev

# Build for production
npm build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable React components
│   │   ├── Header.tsx       # Top navigation
│   │   ├── Sidebar.tsx      # Left navigation
│   │   ├── PredictionChart.tsx
│   │   └── ModelComparison.tsx
│   ├── pages/               # Page components
│   │   ├── Dashboard.tsx    # Main dashboard
│   │   ├── PredictionsPage.tsx
│   │   ├── ModelsPage.tsx
│   │   ├── WatchlistPage.tsx
│   │   └── SettingsPage.tsx
│   ├── store/               # Redux state management
│   │   ├── store.ts         # Store configuration
│   │   └── slices/          # Redux slices
│   │       ├── stocksSlice.ts
│   │       ├── predictionsSlice.ts
│   │       ├── modelsSlice.ts
│   │       ├── uiSlice.ts
│   │       └── authSlice.ts
│   ├── services/            # API client
│   │   └── api.ts           # Axios instance + endpoints
│   ├── hooks/               # Custom React hooks
│   │   ├── useRedux.ts
│   │   ├── useAsync.ts
│   │   ├── useLocalStorage.ts
│   │   └── useDebounce.ts
│   ├── utils/               # Utility functions
│   │   └── formatters.ts
│   ├── types/               # TypeScript types
│   │   └── index.ts
│   ├── App.tsx              # Root component
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── index.html
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── postcss.config.js
├── tsconfig.json
└── .env

## Features

### Week 7: Frontend Scaffold & Visualization
- ✅ React app structure with Vite
- ✅ Redux Toolkit state management
- ✅ Tailwind CSS styling with dark mode
- ✅ Prediction form component
- ✅ Recharts visualization
- ✅ Real-time chart updates

### Week 8: Dashboard & Model Comparison  
- ✅ Dashboard with stats
- ✅ Stock selection grid
- ✅ Price history chart (30-day)
- ✅ Model comparison view
- ✅ Performance rankings (sorted by MAPE)
- ✅ Prediction history timeline

### Week 9: Auth & Polish
- ✅ Authentication structure (Redux slice)
- ✅ User profile management
- ✅ Watchlist feature
- ✅ Settings page
- ✅ Mobile responsive design
- ✅ Dark mode toggle

## Redux Store Structure

### stocks slice
- stocks: Stock[] - List of all stocks
- selectedStock: Stock | null
- watchlist: string[] - Ticker list
- searchQuery: string
- loading, error

### predictions slice
- items: Prediction[] - Prediction history
- current: Prediction | null - Current prediction
- selectedModels: string[]
- trainWindow: number
- forecastHorizon: number
- autoRefresh: boolean

### models slice
- models: Model[] - Available ML models
- comparisons: { [ticker]: ModelEvaluation[] }
- selectedModelId: number | null

### ui slice
- sidebarOpen: boolean
- darkMode: boolean
- notificationCount: number
- toasts: Toast[]

### auth slice
- user: User | null
- isAuthenticated: boolean
- loading, error

## API Integration

All API calls are centralized in `src/services/api.ts`:

```typescript
// Stocks
stocksAPI.list()
stocksAPI.getByTicker(ticker)
stocksAPI.getPrices(ticker, days)

// Predictions
predictionsAPI.run(ticker, trainWindow, forecastHorizon, models)
predictionsAPI.get(predictionId)
predictionsAPI.list(ticker?, status?, skip, limit)

// Models
modelsAPI.list(activeOnly?)
modelsAPI.comparison(ticker, days?)
modelsAPI.metrics(modelId, ticker, days?)
```

## Styling

- **Framework**: Tailwind CSS 3.3.6
- **Dark Mode**: Supported via `dark:` prefix
- **Responsive**: Mobile-first design with breakpoints
- **Component Colors**: CSS custom properties for theming

## Authentication

JWT token stored in localStorage. Auto-logout on 401.

## Development

```bash
# Run dev server with hot reload
npm run dev

# Type checking
npm run type-check

# Linting
npm run lint

# Build bundle
npm run build
```

## Production Deployment

```bash
# Build optimized bundle
npm run build

# Deploy dist/ folder to CDN or static hosting
# Update VITE_API_URL in .env.production
```

## Next Steps

1. **Connect to Backend**: Ensure backend API is running on `localhost:8000`
2. **Test Predictions**: Run predictions via UI and verify data flows to backend
3. **Add Authentication**: Implement JWT login/signup pages
4. **Optimize Bundle**: Code splitting, lazy loading
5. **Setup CI/CD**: Deploy to Vercel/Netlify
