import React, { useEffect, useState } from 'react';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { useAsync } from '../hooks/useAsync';
import { stocksAPI, predictionsAPI, modelsAPI } from '../services/api';
import { setStocks, selectStock } from '../store/slices/stocksSlice';
import { setModels } from '../store/slices/modelsSlice';
import { formatPrice, getChangeColor, formatPercent } from '../utils/formatters';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export const Dashboard: React.FC = () => {
  const dispatch = useAppDispatch();
  const stocks = useAppSelector(state => state.stocks.items);
  const selectedStock = useAppSelector(state => state.stocks.selectedStock);
  const watchlist = useAppSelector(state => state.stocks.watchlist);
  const [chartData, setChartData] = useState<any[]>([]);

  const { data: stocksData, loading: stocksLoading } = useAsync(
    () => stocksAPI.list(0, 10),
    true
  );

  const { data: modelsData } = useAsync(
    () => modelsAPI.list(),
    true
  );

  useEffect(() => {
    if (stocksData?.data) {
      dispatch(setStocks(stocksData.data));
    }
  }, [stocksData, dispatch]);

  useEffect(() => {
    if (modelsData?.data) {
      dispatch(setModels(modelsData.data));
    }
  }, [modelsData, dispatch]);

  useEffect(() => {
    if (selectedStock) {
      // Fetch price history
      stocksAPI.getPrices(selectedStock.ticker, 30).then(res => {
        if (res.data) {
          setChartData(res.data);
        }
      });
    }
  }, [selectedStock]);

  return (
    <div className="space-y-6">
      {/* Header Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard title="Total Stocks" value={stocks.length.toString()} icon="📊" />
        <StatCard title="Watchlist" value={watchlist.length.toString()} icon="⭐" />
        <StatCard title="Models" value="5" icon="🤖" />
        <StatCard title="Predictions" value="---" icon="🔮" />
      </div>

      {/* Stocks Grid */}
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">Popular Stocks</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3">
          {stocks.map(stock => (
            <button
              key={stock.id}
              onClick={() => dispatch(selectStock(stock))}
              className={`p-4 rounded-lg border transition-colors ${
                selectedStock?.id === stock.id
                  ? 'bg-blue-50 dark:bg-blue-900/30 border-blue-500'
                  : 'bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700 hover:border-blue-300'
              }`}
            >
              <p className="font-bold text-lg text-gray-900 dark:text-white">{stock.ticker}</p>
              <p className="text-sm text-gray-600 dark:text-gray-400 truncate">{stock.name}</p>
              <p className="text-sm font-semibold text-gray-900 dark:text-white mt-2">{formatPrice(stock.price)}</p>
              <p className={`text-sm font-medium ${getChangeColor(stock.change)}`}>
                {formatPercent(stock.changePercent)}
              </p>
            </button>
          ))}
        </div>
      </div>

      {/* Price Chart */}
      {selectedStock && (
        <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
            {selectedStock.ticker} - 30 Day History
          </h2>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis dataKey="date" stroke="#6b7280" />
                <YAxis stroke="#6b7280" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #4b5563' }}
                  labelStyle={{ color: '#e5e7eb' }}
                />
                <Line
                  type="monotone"
                  dataKey="close"
                  stroke="#3b82f6"
                  dot={false}
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-80 text-gray-400">
              Loading chart data...
            </div>
          )}
        </div>
      )}
    </div>
  );
};

interface StatCardProps {
  title: string;
  value: string;
  icon: string;
}

const StatCard: React.FC<StatCardProps> = ({ title, value, icon }) => (
  <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm text-gray-600 dark:text-gray-400">{title}</p>
        <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{value}</p>
      </div>
      <span className="text-4xl">{icon}</span>
    </div>
  </div>
);

export default Dashboard;
