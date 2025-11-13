import React from 'react';
import { Navigate } from 'react-router-dom';
import Layout from '../layout/Layout';

interface ProtectedRouteProps {
  children: React.ReactNode;
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children }) => {
  const authToken = localStorage.getItem('authToken');

  if (!authToken) {
    // Redirect to landing page if not authenticated
    return <Navigate to="/" replace />;
  }

  return <Layout>{children}</Layout>;
};

export default ProtectedRoute;