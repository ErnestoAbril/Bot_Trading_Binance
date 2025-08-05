import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

export const apiService = {
  // Trading endpoints
  getTradingStatus: async () => {
    const response = await api.get('/trading/status');
    return response.data;
  },

  startTrading: async () => {
    const response = await api.post('/trading/start');
    return response.data;
  },

  stopTrading: async () => {
    const response = await api.post('/trading/stop');
    return response.data;
  },

  toggleAutoTrading: async () => {
    const response = await api.post('/trading/toggle-auto');
    return response.data;
  },

  getTradesHistory: async (limit = 50) => {
    const response = await api.get(`/trading/trades?limit=${limit}`);
    return response.data;
  },

  getPortfolio: async () => {
    const response = await api.get('/trading/portfolio');
    return response.data;
  },

  getAccountBalance: async () => {
    const response = await api.get('/trading/balance');
    return response.data;
  },

  executeManualTrade: async (symbol, side, amount, orderType = 'market', price = null) => {
    const response = await api.post('/trading/execute-manual-trade', {
      symbol,
      side,
      amount,
      order_type: orderType,
      price
    });
    return response.data;
  },

  // Signals endpoints
  getRecentSignals: async (limit = 20) => {
    const response = await api.get(`/signals/recent?limit=${limit}`);
    return response.data;
  },

  getSignalStatistics: async () => {
    const response = await api.get('/signals/stats');
    return response.data;
  },

  getCurrentAnalysis: async () => {
    const response = await api.get('/signals/current-analysis');
    return response.data;
  },

  // Market data endpoints
  getCurrentPrice: async (symbol) => {
    const response = await api.get(`/market/price/${symbol}`);
    return response.data;
  },

  getKlines: async (symbol, timeframe = '1m', limit = 100) => {
    const response = await api.get(`/market/klines/${symbol}?timeframe=${timeframe}&limit=${limit}`);
    return response.data;
  },

  getEmaAnalysis: async (symbol, timeframe = '1m', limit = 100) => {
    const response = await api.get(`/market/ema-analysis/${symbol}?timeframe=${timeframe}&limit=${limit}`);
    return response.data;
  },

  getMarketOverview: async () => {
    const response = await api.get('/market/market-overview');
    return response.data;
  },
};

// Add request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Add response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export default apiService;
