// API Configuration
// Use empty string to leverage Vite proxy, or full URL for direct connection
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export const API_ENDPOINTS = {
  LOGIN: '/api/token/',
  REFRESH_TOKEN: '/api/token/refresh/',
  VEHICLE_USERS: '/api/vehicle-users/',
};

