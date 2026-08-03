import React, { useEffect } from 'react';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { useAsync } from '../hooks/useAsync';
import { modelsAPI } from '../services/api';
import { setModels, setComparison } from '../store/slices/modelsSlice';
import { ModelComparison } from '../components/ModelComparison';
import { formatDateTime } from '../utils/formatters';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export const ModelsPage: React.FC = () => {
  const dispatch = useAppDispatch();
  const models = useAppSelector(state => state.models.models);
  const selectedStock = useAppSelector(state => state.stocks.selectedStock);
  const [ticker, setTicker] = React.useState('AAPL');
  const [comparisonData, setComparisonData] = React.useState<any[]>([]);

  const { data: modelsData } = useAsync(
    () => modelsAPI.list(),
    true
  );

  const { data: comparisonResponse } = useAsync(
    () => modelsAPI.comparison(ticker),
    ticker ? true : false
  );

  useEffect(() => {
    if (modelsData?.data) {
      dispatch(setModels(modelsData.data));
    }
  }, [modelsData, dispatch]);

  useEffect(() => {
    if (comparisonResponse?.data) {
      dispatch(setComparison({ ticker, data: comparisonResponse.data.comparison }));
      setComparisonData(
        comparisonResponse.data.comparison.map((m: any) => ({
          name: m.model_name,
          mape: m.mape,
          r2: m.r_squared,
          rmse: m.rmse,
        }))
      );
    }
  }, [comparisonResponse, dispatch, ticker]);

  return (
    <div className="space-y-6">
      {/* Models List */}
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">Available Models</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {models.map(model => (
            <div
              key={model.id}
              className="p-4 border border-gray-200 dark:border-gray-800 rounded-lg bg-gray-50 dark:bg-gray-800"
            >
              <p className="font-bold text-gray-900 dark:text-white capitalize">
                {model.name.replace(/_/g, ' ')}
              </p>
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">{model.modelType}</p>
              <div className="mt-3 space-y-1">
                {model.isTrained && (
                  <span className="inline-block bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200 text-xs px-2 py-1 rounded">
                    ✓ Trained
                  </span>
                )}
                {!model.isTrained && (
                  <span className="inline-block bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200 text-xs px-2 py-1 rounded">
                    ⏳ Untrained
                  </span>
                )}
              </div>
              {model.lastTrained && (
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                  Last: {formatDateTime(model.lastTrained)}
                </p>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Model Comparison */}
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Stock Ticker for Comparison
          </label>
          <input
            type="text"
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            placeholder="e.g., AAPL"
            className="w-full md:w-64 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
          />
        </div>

        {comparisonData.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              MAPE vs R² Comparison
            </h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={comparisonData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis dataKey="name" stroke="#6b7280" />
                <YAxis yAxisId="left" stroke="#6b7280" />
                <YAxis yAxisId="right" orientation="right" stroke="#6b7280" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #4b5563' }}
                  labelStyle={{ color: '#e5e7eb' }}
                />
                <Legend />
                <Bar yAxisId="left" dataKey="mape" fill="#ef4444" name="MAPE (%)" />
                <Bar yAxisId="right" dataKey="r2" fill="#10b981" name="R²" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Detailed Comparison */}
      {ticker && <ModelComparison ticker={ticker} comparisons={comparisonResponse?.data?.comparison || []} />}

      {/* Model Information */}
      <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-6">
        <h3 className="font-semibold text-blue-900 dark:text-blue-200 mb-2">Model Information</h3>
        <ul className="text-sm text-blue-800 dark:text-blue-300 space-y-1">
          <li>• <strong>MAPE</strong>: Mean Absolute Percentage Error (lower is better, target &lt;5%)</li>
          <li>• <strong>R²</strong>: Coefficient of Determination (higher is better, target &gt;0.85)</li>
          <li>• <strong>RMSE</strong>: Root Mean Squared Error (lower is better)</li>
          <li>• <strong>Directional Accuracy</strong>: % of correct price direction predictions</li>
        </ul>
      </div>
    </div>
  );
};

export default ModelsPage;
