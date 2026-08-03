import { configureStore } from '@reduxjs/toolkit';
import stocksReducer from './slices/stocksSlice';
import predictionsReducer from './slices/predictionsSlice';
import modelsReducer from './slices/modelsSlice';
import uiReducer from './slices/uiSlice';
import authReducer from './slices/authSlice';

export const store = configureStore({
  reducer: {
    stocks: stocksReducer,
    predictions: predictionsReducer,
    models: modelsReducer,
    ui: uiReducer,
    auth: authReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
