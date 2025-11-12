import React, { createContext, useState, useEffect, useContext } from 'react';
import { authAPI, tokenService } from '../services/api';

const AuthContext = createContext({});

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const token = tokenService.getAccessToken();
      setIsAuthenticated(!!token);
      if (token) {
        // Optionally fetch user info here
        setUser({ token });
      }
    } catch (error) {
      console.error('Error checking auth status:', error);
      setIsAuthenticated(false);
    } finally {
      setLoading(false);
    }
  };

  const login = async (username, password) => {
    try {
      const data = await authAPI.login(username, password);
      setIsAuthenticated(true);
      setUser({ token: data.access });
      return { success: true };
    } catch (error) {
      console.error('Login error:', error);
      console.error('Error details:', {
        message: error.message,
        response: error.response?.data,
        status: error.response?.status,
        statusText: error.response?.statusText,
      });
      
      // Handle different error cases
      let errorMessage = 'Login failed. Please check your credentials.';
      if (error.response?.status === 401) {
        errorMessage = error.response?.data?.detail || 'Invalid username or password.';
      } else if (error.response?.status === 400) {
        errorMessage = error.response?.data?.non_field_errors?.[0] || 
                      error.response?.data?.detail || 
                      'Invalid request. Please check your input.';
      } else if (!error.response) {
        errorMessage = 'Unable to connect to server. Please check if the backend is running.';
      }
      
      return {
        success: false,
        error: errorMessage,
      };
    }
  };

  const logout = async () => {
    try {
      await authAPI.logout();
      setIsAuthenticated(false);
      setUser(null);
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const value = {
    user,
    loading,
    isAuthenticated,
    login,
    logout,
    checkAuthStatus,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

