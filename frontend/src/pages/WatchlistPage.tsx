import React from 'react';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { addToWatchlist, removeFromWatchlist } from '../store/slices/stocksSlice';

export const WatchlistPage: React.FC = () => {
  const dispatch = useAppDispatch();
  const watchlist = useAppSelector(state => state.stocks.watchlist);
  const stocks = useAppSelector(state => state.stocks.items);

  const watchlistStocks = stocks.filter(s => watchlist.includes(s.ticker));

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-gray-900 rounded-lg p-6 border border-gray-200 dark:border-gray-800">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
          My Watchlist ({watchlist.length})
        </h2>

        {watchlistStocks.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {watchlistStocks.map(stock => (
              <div
                key={stock.id}
                className="p-4 border border-gray-200 dark:border-gray-800 rounded-lg bg-gray-50 dark:bg-gray-800 flex justify-between items-start"
              >
                <div>
                  <p className="font-bold text-lg text-gray-900 dark:text-white">{stock.ticker}</p>
                  <p className="text-sm text-gray-600 dark:text-gray-400">{stock.name}</p>
                  <p className="text-sm text-gray-600 dark:text-gray-400">{stock.sector}</p>
                  <p className="text-sm font-semibold text-gray-900 dark:text-white mt-2">
                    ${stock.price.toFixed(2)}
                  </p>
                </div>
                <button
                  onClick={() => dispatch(removeFromWatchlist(stock.ticker))}
                  className="text-red-600 hover:text-red-800 dark:text-red-400 dark:hover:text-red-300"
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500 dark:text-gray-400 mb-4">Your watchlist is empty</p>
            <p className="text-sm text-gray-400 dark:text-gray-500">Add stocks from the dashboard to track them</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default WatchlistPage;
