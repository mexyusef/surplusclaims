import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';

const DashboardPage: React.FC = () => {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Welcome back! Here's an overview of your investments.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Portfolio Value</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">$125,430.50</p>
                <p className="text-sm text-green-600 mt-2">+12.3% this month</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-green-100 flex items-center justify-center">
                <span className="text-green-600 font-bold">💰</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Active Investments</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">24</p>
                <p className="text-sm text-gray-600 mt-2">3 pending approval</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-blue-100 flex items-center justify-center">
                <span className="text-blue-600 font-bold">📊</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Monthly Returns</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">$3,245.80</p>
                <p className="text-sm text-green-600 mt-2">+8.2% vs last month</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-purple-100 flex items-center justify-center">
                <span className="text-purple-600 font-bold">📈</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Risk Score</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">Low</p>
                <p className="text-sm text-gray-600 mt-2">Conservative portfolio</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-yellow-100 flex items-center justify-center">
                <span className="text-yellow-600 font-bold">🛡️</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>Your latest investment transactions</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {[1, 2, 3, 4, 5].map((item) => (
                <div key={item} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                  <div className="flex items-center space-x-3">
                    <div className="h-10 w-10 rounded-full bg-green-100 flex items-center justify-center">
                      <span className="text-green-600">+</span>
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">Green Tech Fund</p>
                      <p className="text-sm text-gray-600">Investment • 2 days ago</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="font-medium text-gray-900">+$5,000.00</p>
                    <p className="text-sm text-green-600">+2.3%</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Button fullWidth className="w-full">
              New Investment
            </Button>
            <Button variant="outline" fullWidth className="w-full">
              Withdraw Funds
            </Button>
            <Button variant="outline" fullWidth className="w-full">
              View Reports
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* Investment Opportunities */}
      <Card>
        <CardHeader>
          <CardTitle>Recommended Investments</CardTitle>
          <CardDescription>Curated opportunities based on your profile</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {['Sustainable Energy Fund', 'Tech Growth Portfolio', 'Real Estate Trust'].map((name, index) => (
              <div key={index} className="p-4 border border-gray-200 rounded-lg hover:border-green-300 hover:shadow-md transition-all cursor-pointer">
                <h4 className="font-medium text-gray-900">{name}</h4>
                <p className="text-sm text-gray-600 mt-1">Expected return: 8-12% annually</p>
                <p className="text-sm text-green-600 mt-2">Low risk • ESG focused</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default DashboardPage;