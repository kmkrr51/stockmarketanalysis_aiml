import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface Model {
  id: number;
  name: string;
  displayName: string;
  modelType: string;
  isTrained: boolean;
  description: string;
  lastTrained: string | null;
}

interface ModelEvaluation {
  modelId: number;
  modelName: string;
  mse: number;
  mae: number;
  rmse: number;
  mape: number;
  r2: number;
  directionalAccuracy: number;
  evalDate: string;
}

interface ModelsState {
  models: Model[];
  comparisons: {
    [ticker: string]: ModelEvaluation[];
  };
  selectedModelId: number | null;
  loading: boolean;
  error: string | null;
}

const initialState: ModelsState = {
  models: [],
  comparisons: {},
  selectedModelId: null,
  loading: false,
  error: null,
};

const modelsSlice = createSlice({
  name: 'models',
  initialState,
  reducers: {
    setModels: (state, action: PayloadAction<Model[]>) => {
      state.models = action.payload;
    },
    setComparison: (state, action: PayloadAction<{ ticker: string; data: ModelEvaluation[] }>) => {
      state.comparisons[action.payload.ticker] = action.payload.data;
    },
    selectModel: (state, action: PayloadAction<number>) => {
      state.selectedModelId = action.payload;
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
  },
});

export const {
  setModels,
  setComparison,
  selectModel,
  setLoading,
  setError,
} = modelsSlice.actions;

export default modelsSlice.reducer;
