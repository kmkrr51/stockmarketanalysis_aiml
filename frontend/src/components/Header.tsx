import React from 'react';
import { Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { toggleDarkMode } from '../store/slices/uiSlice';

export const Header: React.FC = () => {
  const dispatch = useAppDispatch();
  const darkMode = useAppSelector(state => state.ui.darkMode);
  const user = useAppSelector(state => state.auth.user);

  return (
    <header className="bg-white dark:bg-gray-950 border-b border-gray-200 dark:border-gray-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-blue-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">📈</span>
            </div>
            <span className="text-xl font-bold text-gray-900 dark:text-white">StockAI</span>
          </Link>

          <nav className="hidden md:flex items-center space-x-8">
            <Link to="/" className="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white">
              Dashboard
            </Link>
            <Link to="/predictions" className="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white">
              Predictions
            </Link>
            <Link to="/models" className="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white">
              Models
            </Link>
          </nav>

          <div className="flex items-center space-x-4">
            <button
              onClick={() => dispatch(toggleDarkMode())}
              className="p-2 rounded-lg bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700"
            >
              {darkMode ? '☀️' : '🌙'}
            </button>
            {user && (
              <div className="flex items-center space-x-2">
                <span className="text-sm text-gray-600 dark:text-gray-400">{user.email}</span>
                <div className="w-8 h-8 bg-gradient-to-br from-purple-400 to-pink-600 rounded-full"></div>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
