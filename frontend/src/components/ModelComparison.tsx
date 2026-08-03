import React from 'react';
import { ModelEvaluation } from '../types';
import { formatMetric, getPredictionStatusColor } from '../utils/formatters';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ScatterChart, Scatter } from 'recharts';

interface ModelComparisonProps {
  ticker: string;
  comparisons: ModelEvaluation[];
}

export const ModelComparison: React.FC<ModelComparisonProps> = ({ ticker, comparisons }) => {
  if (!comparisons || comparisons.length === 0) {
    return (
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Model Comparison</h3>
        <p className="text-gray-500 dark:text-gray-400">No model comparisons available yet.</p>
      </div>
    );
  }

  // Sort by MAPE
  const sortedComparisons = [...comparisons].sort((a, b) => a.mape - b.mape);

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
          {ticker} Model Performance Rankings
        </h3>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200 dark:border-gray-800">
                <th className="text-left py-3 px-4 font-medium text-gray-600 dark:text-gray-400">Model</th>
                <th className="text-right py-3 px-4 font-medium text-gray-600 dark:text-gray-400">MAPE</th>
                <th className="text-right py-3 px-4 font-medium text-gray-600 dark:text-gray-400">R²</th>
                <th className="text-right py-3 px-4 font-medium text-gray-600 dark:text-gray-400">RMSE</th>
                <th className="text-right py-3 px-4 font-medium text-gray-600 dark:text-gray-400">Dir. Accuracy</th>
              </tr>
            </thead>
            <tbody>
              {sortedComparisons.map((comparison, index) => (
                <tr
                  key={comparison.modelId}
                  className={`border-b border-gray-100 dark:border-gray-800 ${
                    index === 0 ? 'bg-green-50 dark:bg-green-900/20' : ''
                  }`}
                >
                  <td className="py-3 px-4">
                    <div className="flex items-center space-x-2">
                      {index === 0 && <span className="text-xl">🏆</span>}
                      <span className="font-medium text-gray-900 dark:text-white capitalize">
                        {comparison.modelName.replace('_', ' ')}
                      </span>
                    </div>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <span className="text-gray-900 dark:text-white font-semibold">
                      {comparison.mape.toFixed(2)}%
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <span className="text-gray-900 dark:text-white">{comparison.r2.toFixed(4)}</span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <span className="text-gray-900 dark:text-white">{comparison.rmse.toFixed(4)}</span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <span className="text-gray-900 dark:text-white">{comparison.directionalAccuracy.toFixed(2)}%</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">MAPE vs R² Comparison</h3>
        <ResponsiveContainer width="100%" height={300}>
          <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="mape" name="MAPE (%)" stroke="#6b7280" />
            <YAxis dataKey="r2" name="R²" stroke="#6b7280" />
            <Tooltip
              contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #4b5563' }}
              labelStyle={{ color: '#e5e7eb' }}
              cursor={{ strokeDasharray: '3 3' }}
            />
            <Legend />
            <Scatter
              name="Models"
              data={sortedComparisons}
              fill="#3b82f6"
              shape="circle"
            />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default ModelComparison;
