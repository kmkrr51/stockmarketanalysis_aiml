import React, { useEffect, useState } from 'react';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { useAsync } from '../hooks/useAsync';
import { predictionsAPI, modelsAPI } from '../services/api';
import {
  setCurrentPrediction,
  setSelectedModels,
  setTrainWindow,
  setForecastHorizon,
} from '../store/slices/predictionsSlice';
import { PredictionChart } from '../components/PredictionChart';
import { Prediction } from '../types';
import { formatDateTime, getPredictionStatusColor } from '../utils/formatters';

export const PredictionsPage: React.FC = () => {
  const dispatch = useAppDispatch();
  const selectedStock = useAppSelector(state => state.stocks.selectedStock);
  const currentPrediction = useAppSelector(state => state.predictions.current);
  const selectedModels = useAppSelector(state => state.predictions.selectedModels);
  const trainWindow = useAppSelector(state => state.predictions.trainWindow);
  const forecastHorizon = useAppSelector(state => state.predictions.forecastHorizon);
  const [ticker, setTicker] = useState('AAPL');
  const [loading, setLoading] = useState(false);
  const [pollInterval, setPollInterval] = useState<NodeJS.Timeout | null>(null);

  const { data: predictionsData } = useAsync(
    () => predictionsAPI.list(ticker, undefined, 0, 20),
    false
  );

  const handleRunPrediction = async () => {
    if (!ticker.trim()) return;

    setLoading(true);
    try {
      const response = await predictionsAPI.run(ticker, trainWindow, forecastHorizon, selectedModels);
      const predictionId = response.data.prediction_id;

      // Start polling
      const interval = setInterval(async () => {
        try {
          const result = await predictionsAPI.get(predictionId);
          dispatch(setCurrentPrediction(result.data));

          if (result.data.status === 'completed' || result.data.status === 'failed') {
            clearInterval(interval);
            setPollInterval(null);
          }
        } catch (error) {
          console.error('Polling error:', error);
        }
      }, 2000);

      setPollInterval(interval);
    } catch (error) {
      console.error('Error running prediction:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    return () => {
      if (pollInterval) {
        clearInterval(pollInterval);
      }
    };
  }, [pollInterval]);

  return (
    <div className="space-y-6">
      {/* Prediction Form */}
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">Run Prediction</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Stock Ticker
            </label>
            <input
              type="text"
              value={ticker}
              onChange={(e) => setTicker(e.target.value.toUpperCase())}
              placeholder="e.g., AAPL, GOOGL"
              className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Training Window (days)
            </label>
            <input
              type="number"
              value={trainWindow}
              onChange={(e) => dispatch(setTrainWindow(Number(e.target.value)))}
              min={30}
              max={1000}
              className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Forecast Horizon (days)
            </label>
            <input
              type="number"
              value={forecastHorizon}
              onChange={(e) => dispatch(setForecastHorizon(Number(e.target.value)))}
              min={1}
              max={365}
              className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Select Models
            </label>
            <div className="space-y-2">
              {['linear_regression', 'random_forest', 'xgboost'].map(model => (
                <label key={model} className="flex items-center">
                  <input
                    type="checkbox"
                    checked={selectedModels.includes(model)}
                    onChange={(e) => {
                      if (e.target.checked) {
                        dispatch(setSelectedModels([...selectedModels, model]));
                      } else {
                        dispatch(setSelectedModels(selectedModels.filter(m => m !== model)));
                      }
                    }}
                    className="w-4 h-4 rounded"
                  />
                  <span className="ml-2 text-sm text-gray-700 dark:text-gray-300 capitalize">
                    {model.replace('_', ' ')}
                  </span>
                </label>
              ))}
            </div>
          </div>
        </div>

        <button
          onClick={handleRunPrediction}
          disabled={loading || !ticker.trim()}
          className="w-full px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium rounded-lg transition-colors"
        >
          {loading ? 'Running...' : 'Run Prediction'}
        </button>
      </div>

      {/* Current Prediction */}
      {currentPrediction && (
        <div className="space-y-4">
          <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold text-gray-900 dark:text-white">{currentPrediction.ticker}</h2>
              <span className={`px-4 py-2 rounded-full text-sm font-medium ${getPredictionStatusColor(currentPrediction.status)}`}>
                {currentPrediction.status.toUpperCase()}
              </span>
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Created: {formatDateTime(currentPrediction.createdAt)}
            </p>
          </div>

          {currentPrediction.status === 'completed' && (
            <PredictionChart prediction={currentPrediction} ticker={currentPrediction.ticker} />
          )}

          {currentPrediction.status === 'processing' && (
            <div className="bg-blue-50 dark:bg-blue-900/30 border border-blue-200 dark:border-blue-800 rounded-lg p-6">
              <p className="text-blue-800 dark:text-blue-200">
                ⏳ Prediction processing... Checking status in real-time
              </p>
            </div>
          )}

          {currentPrediction.error && (
            <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-lg p-6">
              <p className="text-red-800 dark:text-red-200">
                ❌ Error: {currentPrediction.error}
              </p>
            </div>
          )}
        </div>
      )}

      {/* Prediction History */}
      {predictionsData?.data && predictionsData.data.length > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">Recent Predictions</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {predictionsData.data.map(pred => (
              <button
                key={pred.id}
                onClick={() => dispatch(setCurrentPrediction(pred))}
                className="w-full flex items-center justify-between p-3 hover:bg-gray-50 dark:hover:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-800"
              >
                <div className="text-left">
                  <p className="font-medium text-gray-900 dark:text-white">{pred.ticker}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">{formatDateTime(pred.createdAt)}</p>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${getPredictionStatusColor(pred.status)}`}>
                  {pred.status}
                </span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default PredictionsPage;
