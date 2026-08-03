import React, { useState, useEffect } from 'react';
import { predictionsAPI } from '../services/api';
import { Prediction } from '../types';
import { formatPrice, formatDate, getPredictionStatusColor } from '../utils/formatters';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, AreaChart } from 'recharts';

interface PredictionChartProps {
  prediction: Prediction;
  ticker: string;
}

export const PredictionChart: React.FC<PredictionChartProps> = ({ prediction, ticker }) => {
  const [chartData, setChartData] = useState<any[]>([]);

  useEffect(() => {
    if (prediction.predictions && prediction.predictions.length > 0) {
      const data = prediction.predictions.map((price, index) => ({
        day: index + 1,
        price: parseFloat(price.toFixed(2)),
        upper: parseFloat((prediction.confidenceUpper?.[index] || price).toFixed(2)),
        lower: parseFloat((prediction.confidenceLower?.[index] || price).toFixed(2)),
      }));
      setChartData(data);
    }
  }, [prediction]);

  return (
    <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">{ticker} Price Forecast</h3>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          {prediction.forecastHorizon} day forecast with 95% confidence intervals
        </p>
      </div>

      {chartData.length > 0 ? (
        <ResponsiveContainer width="100%" height={400}>
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8}/>
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="day" stroke="#6b7280" />
            <YAxis stroke="#6b7280" />
            <Tooltip
              contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #4b5563' }}
              labelStyle={{ color: '#e5e7eb' }}
              formatter={(value: any) => formatPrice(value)}
            />
            <Legend />
            <Area
              type="monotone"
              dataKey="upper"
              fill="transparent"
              stroke="#ef4444"
              strokeOpacity={0.5}
              name="Upper CI"
            />
            <Area
              type="monotone"
              dataKey="price"
              fill="url(#colorPrice)"
              stroke="#3b82f6"
              strokeWidth={2}
              name="Prediction"
            />
            <Area
              type="monotone"
              dataKey="lower"
              fill="transparent"
              stroke="#10b981"
              strokeOpacity={0.5}
              name="Lower CI"
            />
          </AreaChart>
        </ResponsiveContainer>
      ) : (
        <div className="flex items-center justify-center h-80 text-gray-400">
          No prediction data available
        </div>
      )}

      <div className="mt-6 grid grid-cols-4 gap-4">
        <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">Status</p>
          <span className={`inline-block mt-1 px-3 py-1 rounded-full text-xs font-medium ${getPredictionStatusColor(prediction.status)}`}>
            {prediction.status.toUpperCase()}
          </span>
        </div>
        <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">Forecast Horizon</p>
          <p className="text-lg font-semibold text-gray-900 dark:text-white mt-1">{prediction.forecastHorizon} days</p>
        </div>
        <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">Training Window</p>
          <p className="text-lg font-semibold text-gray-900 dark:text-white mt-1">{prediction.trainWindow} days</p>
        </div>
        <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">Execution Time</p>
          <p className="text-lg font-semibold text-gray-900 dark:text-white mt-1">{prediction.executionTimeMs}ms</p>
        </div>
      </div>
    </div>
  );
};

export default PredictionChart;
