import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface Prediction {
  id: number;
  ticker: string;
  status: 'queued' | 'processing' | 'completed' | 'failed';
  models: string[];
  predictions: number[];
  confidenceUpper: number[];
  confidenceLower: number[];
  trainWindow: number;
  forecastHorizon: number;
  executionTimeMs: number;
  createdAt: string;
  error?: string;
}

interface PredictionsState {
  items: Prediction[];
  current: Prediction | null;
  selectedModels: string[];
  trainWindow: number;
  forecastHorizon: number;
  loading: boolean;
  error: string | null;
  autoRefresh: boolean;
}

const initialState: PredictionsState = {
  items: [],
  current: null,
  selectedModels: ['linear_regression', 'random_forest', 'xgboost'],
  trainWindow: 180,
  forecastHorizon: 30,
  loading: false,
  error: null,
  autoRefresh: true,
};

const predictionsSlice = createSlice({
  name: 'predictions',
  initialState,
  reducers: {
    setPredictions: (state, action: PayloadAction<Prediction[]>) => {
      state.items = action.payload;
    },
    setCurrentPrediction: (state, action: PayloadAction<Prediction | null>) => {
      state.current = action.payload;
    },
    addPrediction: (state, action: PayloadAction<Prediction>) => {
      state.items.unshift(action.payload);
    },
    updatePrediction: (state, action: PayloadAction<Prediction>) => {
      const index = state.items.findIndex(p => p.id === action.payload.id);
      if (index !== -1) {
        state.items[index] = action.payload;
      }
    },
    setSelectedModels: (state, action: PayloadAction<string[]>) => {
      state.selectedModels = action.payload;
    },
    setTrainWindow: (state, action: PayloadAction<number>) => {
      state.trainWindow = action.payload;
    },
    setForecastHorizon: (state, action: PayloadAction<number>) => {
      state.forecastHorizon = action.payload;
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setAutoRefresh: (state, action: PayloadAction<boolean>) => {
      state.autoRefresh = action.payload;
    },
    clearPredictions: (state) => {
      state.items = [];
      state.current = null;
    },
  },
});

export const {
  setPredictions,
  setCurrentPrediction,
  addPrediction,
  updatePrediction,
  setSelectedModels,
  setTrainWindow,
  setForecastHorizon,
  setLoading,
  setError,
  setAutoRefresh,
  clearPredictions,
} = predictionsSlice.actions;

export default predictionsSlice.reducer;
