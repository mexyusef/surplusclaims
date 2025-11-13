import React from 'react';
import LandingPage from '../../pages/LandingPage';
import DashboardPage from '../../pages/DashboardPage';
import Layout from '../layout/Layout';

const AuthRouter: React.FC = () => {
  const authToken = localStorage.getItem('authToken');

  if (!authToken) {
    // If not authenticated, show landing page
    return <LandingPage />;
  }

  // If authenticated, show dashboard with layout
  return <Layout><DashboardPage /></Layout>;
};

export default AuthRouter;