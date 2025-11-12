import React from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import AppNavigator from './navigation/AppNavigator';

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppNavigator />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;

