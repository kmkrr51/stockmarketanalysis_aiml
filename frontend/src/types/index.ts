export interface Stock {
  id: string;
  ticker: string;
  name: string;
  sector: string;
  price: number;
  change: number;
  changePercent: number;
}

export interface StockPrice {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface Prediction {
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

export interface Model {
  id: number;
  name: string;
  displayName: string;
  modelType: string;
  isTrained: boolean;
  description: string;
  lastTrained: string | null;
}

export interface ModelEvaluation {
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

export interface User {
  id: string;
  email: string;
  username: string;
  token: string;
  createdAt: string;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
  service: string;
}
