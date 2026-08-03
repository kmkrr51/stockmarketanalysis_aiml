import axios, { AxiosError } from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Stock endpoints
export const stocksAPI = {
  list: (skip: number = 0, limit: number = 100) =>
    apiClient.get('/stocks', { params: { skip, limit } }),
  getByTicker: (ticker: string) =>
    apiClient.get(`/stocks/${ticker}`),
  getPrices: (ticker: string, days: number = 30) =>
    apiClient.get(`/stocks/${ticker}/prices`, { params: { days } }),
};

// Prediction endpoints
export const predictionsAPI = {
  run: (ticker: string, trainWindow: number = 180, forecastHorizon: number = 30, models: string[] = []) =>
    apiClient.post('/predictions/run', null, {
      params: { ticker, train_window: trainWindow, forecast_horizon: forecastHorizon, models },
    }),
  get: (predictionId: number) =>
    apiClient.get(`/predictions/${predictionId}`),
  list: (ticker?: string, status?: string, skip: number = 0, limit: number = 100) =>
    apiClient.get('/predictions', { params: { ticker, status, skip, limit } }),
};

// Model endpoints
export const modelsAPI = {
  list: (activeOnly: boolean = true) =>
    apiClient.get('/models', { params: { active_only: activeOnly } }),
  comparison: (ticker: string, days: number = 30) =>
    apiClient.get('/models/comparison', { params: { ticker, days } }),
  metrics: (modelId: number, ticker: string, days: number = 30) =>
    apiClient.get(`/models/${modelId}/metrics`, { params: { ticker, days } }),
};

// Health endpoints
export const healthAPI = {
  check: () => apiClient.get('/health'),
  version: () => apiClient.get('/version'),
};

export default apiClient;
