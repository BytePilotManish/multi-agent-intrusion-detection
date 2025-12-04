import { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

/**
 * Custom hook for API calls
 */
export const useApi = (endpoint, options = {}) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await api.get(endpoint, options);
      setData(response.data);
    } catch (err) {
      setError(err.message);
      console.error('API Error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (options.autoFetch !== false) {
      fetchData();
      
      // Set up polling if interval is specified
      if (options.interval) {
        const intervalId = setInterval(fetchData, options.interval);
        return () => clearInterval(intervalId);
      }
    }
  }, [endpoint, options.autoFetch, options.interval]);

  return { data, loading, error, refetch: fetchData };
};

/**
 * API methods
 */
export const apiMethods = {
  // Auth
  login: async (credentials) => {
    const response = await api.post('/auth/login', credentials);
    return response.data;
  },

  // Threats
  getLatestThreats: async () => {
    const response = await api.get('/threats/latest');
    return response.data;
  },

  // Alerts
  getAlerts: async (filters = {}) => {
    const response = await api.get('/alerts', { params: filters });
    return response.data;
  },

  // Agents
  getAgentStatus: async () => {
    const response = await api.get('/agents/status');
    return response.data;
  },

  // Logs
  getLogs: async (filters = {}) => {
    const response = await api.get('/logs', { params: filters });
    return response.data;
  },

  // Settings
  getSettings: async () => {
    const response = await api.get('/settings');
    return response.data;
  },

  updateSettings: async (settings) => {
    const response = await api.post('/settings/update', settings);
    return response.data;
  },
};

export default api;

