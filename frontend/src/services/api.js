import axios from 'axios';
import { API_BASE_URL, API_ENDPOINTS } from '../config';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Token storage keys
const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';

// Token management using localStorage
export const tokenService = {
  getAccessToken() {
    try {
      return localStorage.getItem(ACCESS_TOKEN_KEY);
    } catch (error) {
      console.error('Error getting access token:', error);
      return null;
    }
  },

  getRefreshToken() {
    try {
      return localStorage.getItem(REFRESH_TOKEN_KEY);
    } catch (error) {
      console.error('Error getting refresh token:', error);
      return null;
    }
  },

  setTokens(accessToken, refreshToken) {
    try {
      localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
      localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
    } catch (error) {
      console.error('Error setting tokens:', error);
    }
  },

  clearTokens() {
    try {
      localStorage.removeItem(ACCESS_TOKEN_KEY);
      localStorage.removeItem(REFRESH_TOKEN_KEY);
    } catch (error) {
      console.error('Error clearing tokens:', error);
    }
  },
};

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = tokenService.getAccessToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If error is 401 and we haven't tried to refresh yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = tokenService.getRefreshToken();
        if (!refreshToken) {
          throw new Error('No refresh token available');
        }

        // Try to refresh the token
        const response = await axios.post(
          `${API_BASE_URL}${API_ENDPOINTS.REFRESH_TOKEN}`,
          { refresh: refreshToken }
        );

        const { access } = response.data;
        tokenService.setTokens(access, refreshToken);

        // Retry original request with new token
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return api(originalRequest);
      } catch (refreshError) {
        // Refresh failed, clear tokens and redirect to login
        tokenService.clearTokens();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// API methods
export const authAPI = {
  async login(username, password) {
    try {
      const response = await api.post(API_ENDPOINTS.LOGIN, {
        username,
        password,
      });
      const { access, refresh } = response.data;
      tokenService.setTokens(access, refresh);
      return response.data;
    } catch (error) {
      console.error('Login API error:', error);
      console.error('Response:', error.response?.data);
      throw error;
    }
  },

  async logout() {
    tokenService.clearTokens();
  },
};

export const vehicleUserAPI = {
  async getAll(params = {}) {
    const response = await api.get(API_ENDPOINTS.VEHICLE_USERS, { params });
    return response.data;
  },

  async getById(id) {
    const response = await api.get(`${API_ENDPOINTS.VEHICLE_USERS}${id}/`);
    return response.data;
  },

  async create(data) {
    const response = await api.post(API_ENDPOINTS.VEHICLE_USERS, data);
    return response.data;
  },

  async update(id, data) {
    const response = await api.patch(`${API_ENDPOINTS.VEHICLE_USERS}${id}/`, data);
    return response.data;
  },

  async delete(id) {
    await api.delete(`${API_ENDPOINTS.VEHICLE_USERS}${id}/`);
  },

  async search(query, page = 1) {
    const response = await api.get(API_ENDPOINTS.VEHICLE_USERS, {
      params: { search: query, page },
    });
    return response.data;
  },

  async searchElasticsearch(query, size = 20) {
    const response = await api.get(`${API_ENDPOINTS.VEHICLE_USERS}search-es/`, {
      params: { q: query, size },
    });
    return response.data;
  },
};

export default api;

