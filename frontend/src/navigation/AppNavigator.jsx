import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import LoginScreen from '../screens/LoginScreen';
import VehicleUserListScreen from '../screens/VehicleUserListScreen';
import ElasticsearchSearchScreen from '../screens/ElasticsearchSearchScreen';
import ElasticsearchGridScreen from '../screens/ElasticsearchGridScreen';
import AddVehicleUserScreen from '../screens/AddVehicleUserScreen';
import EditVehicleUserScreen from '../screens/EditVehicleUserScreen';
import './AppNavigator.css';

const AppNavigator = () => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="center-container">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={!isAuthenticated ? <LoginScreen /> : <Navigate to="/" replace />}
      />
      <Route
        path="/"
        element={isAuthenticated ? <VehicleUserListScreen /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/search-es"
        element={isAuthenticated ? <ElasticsearchSearchScreen /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/search-es-grid"
        element={isAuthenticated ? <ElasticsearchGridScreen /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/add"
        element={isAuthenticated ? <AddVehicleUserScreen /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/edit/:id"
        element={isAuthenticated ? <EditVehicleUserScreen /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/vehicle-users/:id/edit"
        element={isAuthenticated ? <EditVehicleUserScreen /> : <Navigate to="/login" replace />}
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
};

export default AppNavigator;

