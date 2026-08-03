import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface Stock {
  id: string;
  ticker: string;
  name: string;
  sector: string;
  price: number;
  change: number;
  changePercent: number;
}

interface StocksState {
  items: Stock[];
  selectedStock: Stock | null;
  searchQuery: string;
  watchlist: string[];
  loading: boolean;
  error: string | null;
}

const initialState: StocksState = {
  items: [],
  selectedStock: null,
  searchQuery: '',
  watchlist: [],
  loading: false,
  error: null,
};

const stocksSlice = createSlice({
  name: 'stocks',
  initialState,
  reducers: {
    setStocks: (state, action: PayloadAction<Stock[]>) => {
      state.items = action.payload;
    },
    selectStock: (state, action: PayloadAction<Stock>) => {
      state.selectedStock = action.payload;
    },
    setSearchQuery: (state, action: PayloadAction<string>) => {
      state.searchQuery = action.payload;
    },
    addToWatchlist: (state, action: PayloadAction<string>) => {
      if (!state.watchlist.includes(action.payload)) {
        state.watchlist.push(action.payload);
      }
    },
    removeFromWatchlist: (state, action: PayloadAction<string>) => {
      state.watchlist = state.watchlist.filter(t => t !== action.payload);
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
  },
});

export const {
  setStocks,
  selectStock,
  setSearchQuery,
  addToWatchlist,
  removeFromWatchlist,
  setLoading,
  setError,
} = stocksSlice.actions;

export default stocksSlice.reducer;
