import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import {
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  ChartBarIcon,
  CalendarIcon,
  CurrencyDollarIcon,
  PlusIcon,
} from '@heroicons/react/24/outline';

const PortfolioPage: React.FC = () => {
  const [selectedPeriod, setSelectedPeriod] = useState('1Y');

  const periods = [
    { id: '1M', name: '1 Month' },
    { id: '3M', name: '3 Months' },
    { id: '6M', name: '6 Months' },
    { id: '1Y', name: '1 Year' },
    { id: 'ALL', name: 'All Time' },
  ];

  const portfolioSummary = {
    totalValue: 125430.50,
    totalInvested: 100000,
    totalReturns: 25430.50,
    returnPercentage: 25.43,
    dayChange: 1234.50,
    dayChangePercentage: 0.99,
  };

  const assetAllocation = [
    { name: 'Equity Funds', value: 62300, percentage: 49.7, color: 'bg-green-500' },
    { name: 'Bonds', value: 25100, percentage: 20.0, color: 'bg-blue-500' },
    { name: 'Real Estate', value: 18800, percentage: 15.0, color: 'bg-purple-500' },
    { name: 'Commodities', value: 12500, percentage: 10.0, color: 'bg-orange-500' },
    { name: 'Cryptocurrency', value: 6730.50, percentage: 5.3, color: 'bg-yellow-500' },
  ];

  const holdings = [
    {
      id: 1,
      name: 'Green Energy Future Fund',
      type: 'Equity Fund',
      shares: 150,
      avgCost: 85.20,
      currentPrice: 102.40,
      marketValue: 15360,
      gainLoss: 2568,
      gainLossPercentage: 20.07,
      dayChange: 1.2,
    },
    {
      id: 2,
      name: 'Tech Innovation Portfolio',
      type: 'Equity Fund',
      shares: 75,
      avgCost: 320.50,
      currentPrice: 418.90,
      marketValue: 31417.50,
      gainLoss: 7380,
      gainLossPercentage: 30.67,
      dayChange: 2.8,
    },
    {
      id: 3,
      name: 'Stable Government Bonds',
      type: 'Bond',
      shares: 500,
      avgCost: 98.50,
      currentPrice: 101.20,
      marketValue: 50600,
      gainLoss: 1350,
      gainLossPercentage: 2.74,
      dayChange: 0.1,
    },
    {
      id: 4,
      name: 'Urban Real Estate Trust',
      type: 'Real Estate',
      shares: 120,
      avgCost: 145.80,
      currentPrice: 142.30,
      marketValue: 17076,
      gainLoss: -420,
      gainLossPercentage: -2.40,
      dayChange: -0.8,
    },
    {
      id: 5,
      name: 'Digital Gold Reserve',
      type: 'Commodity',
      shares: 85,
      avgCost: 156.40,
      currentPrice: 168.90,
      marketValue: 14356.50,
      gainLoss: 1062.50,
      gainLossPercentage: 8.00,
      dayChange: 0.6,
    },
  ];

  const recentTransactions = [
    {
      id: 1,
      type: 'buy',
      investment: 'Green Energy Future Fund',
      amount: 5000,
      shares: 48.83,
      price: 102.40,
      date: '2024-01-15',
    },
    {
      id: 2,
      type: 'sell',
      investment: 'Tech Innovation Portfolio',
      amount: 3215.50,
      shares: 7.67,
      price: 418.90,
      date: '2024-01-10',
    },
    {
      id: 3,
      type: 'dividend',
      investment: 'Stable Government Bonds',
      amount: 125.00,
      shares: 0,
      price: 0,
      date: '2024-01-08',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Portfolio Overview</h1>
          <p className="text-gray-600 mt-2">Track your investment performance and allocation</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="flex items-center space-x-2">
            <CalendarIcon className="h-4 w-4" />
            <span>Schedule Review</span>
          </Button>
          <Button className="flex items-center space-x-2">
            <PlusIcon className="h-4 w-4" />
            <span>Add Investment</span>
          </Button>
        </div>
      </div>

      {/* Portfolio Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Value</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  ${portfolioSummary.totalValue.toLocaleString()}
                </p>
                <div className="flex items-center space-x-1 mt-2">
                  {portfolioSummary.dayChange >= 0 ? (
                    <ArrowTrendingUpIcon className="h-4 w-4 text-green-600" />
                  ) : (
                    <ArrowTrendingDownIcon className="h-4 w-4 text-red-600" />
                  )}
                  <span className={`text-sm ${
                    portfolioSummary.dayChange >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    ${Math.abs(portfolioSummary.dayChange).toLocaleString()} ({portfolioSummary.dayChangePercentage}%)
                  </span>
                </div>
              </div>
              <div className="h-12 w-12 rounded-lg bg-blue-100 flex items-center justify-center">
                <CurrencyDollarIcon className="h-6 w-6 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Invested</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  ${portfolioSummary.totalInvested.toLocaleString()}
                </p>
                <p className="text-sm text-gray-600 mt-2">Initial capital</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-gray-100 flex items-center justify-center">
                <span className="text-gray-600 font-bold">💰</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Returns</p>
                <p className="text-2xl font-bold text-green-600 mt-1">
                  ${portfolioSummary.totalReturns.toLocaleString()}
                </p>
                <p className="text-sm text-green-600 mt-2">+{portfolioSummary.returnPercentage}%</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-green-100 flex items-center justify-center">
                <ArrowTrendingUpIcon className="h-6 w-6 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Holdings</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{holdings.length}</p>
                <p className="text-sm text-gray-600 mt-2">Active investments</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-purple-100 flex items-center justify-center">
                <ChartBarIcon className="h-6 w-6 text-purple-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Best Performer</p>
                <p className="text-lg font-bold text-gray-900 mt-1">Tech Fund</p>
                <p className="text-sm text-green-600 mt-2">+30.67%</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-orange-100 flex items-center justify-center">
                <span className="text-orange-600 font-bold">🏆</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Asset Allocation and Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Asset Allocation</CardTitle>
                <CardDescription>Distribution of your investments across different asset classes</CardDescription>
              </div>
              <div className="flex space-x-2">
                {periods.map((period) => (
                  <button
                    key={period.id}
                    onClick={() => setSelectedPeriod(period.id)}
                    className={`px-3 py-1 rounded-lg text-sm font-medium transition-all ${
                      selectedPeriod === period.id
                        ? 'bg-green-600 text-white'
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                  >
                    {period.name}
                  </button>
                ))}
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {assetAllocation.map((asset) => (
                <div key={asset.name} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-900">{asset.name}</span>
                    <span className="text-sm text-gray-600">
                      ${asset.value.toLocaleString()} ({asset.percentage}%)
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`${asset.color} h-2 rounded-full transition-all duration-500`}
                      style={{ width: `${asset.percentage}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Portfolio Health</CardTitle>
            <CardDescription>Overall risk and performance metrics</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-green-100 mb-4">
                <span className="text-2xl font-bold text-green-600">A+</span>
              </div>
              <h3 className="text-lg font-semibold text-gray-900">Excellent</h3>
              <p className="text-sm text-gray-600">Your portfolio is performing well</p>
            </div>
            <div className="space-y-3 pt-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Risk Score</span>
                <span className="text-sm font-medium text-yellow-600">Medium</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Diversification</span>
                <span className="text-sm font-medium text-green-600">Good</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Liquidity</span>
                <span className="text-sm font-medium text-blue-600">High</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Holdings Table */}
      <Card>
        <CardHeader>
          <CardTitle>Your Holdings</CardTitle>
          <CardDescription>Detailed breakdown of your current investments</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Investment</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Shares</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Avg Cost</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Current Price</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Market Value</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Gain/Loss</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-700">Day Change</th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-700">Actions</th>
                </tr>
              </thead>
              <tbody>
                {holdings.map((holding) => (
                  <tr key={holding.id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-3 px-4">
                      <div>
                        <p className="font-medium text-gray-900">{holding.name}</p>
                        <p className="text-sm text-gray-600">{holding.type}</p>
                      </div>
                    </td>
                    <td className="text-right py-3 px-4 text-sm text-gray-900">{holding.shares}</td>
                    <td className="text-right py-3 px-4 text-sm text-gray-900">${holding.avgCost}</td>
                    <td className="text-right py-3 px-4 text-sm text-gray-900">${holding.currentPrice}</td>
                    <td className="text-right py-3 px-4 text-sm font-medium text-gray-900">
                      ${holding.marketValue.toLocaleString()}
                    </td>
                    <td className="text-right py-3 px-4">
                      <div className="flex flex-col items-end">
                        <span className={`text-sm font-medium ${
                          holding.gainLoss >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          ${Math.abs(holding.gainLoss).toLocaleString()}
                        </span>
                        <span className={`text-xs ${
                          holding.gainLoss >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {holding.gainLoss >= 0 ? '+' : ''}{holding.gainLossPercentage}%
                        </span>
                      </div>
                    </td>
                    <td className="text-right py-3 px-4">
                      <div className="flex items-center justify-end space-x-1">
                        {holding.dayChange >= 0 ? (
                          <ArrowTrendingUpIcon className="h-4 w-4 text-green-600" />
                        ) : (
                          <ArrowTrendingDownIcon className="h-4 w-4 text-red-600" />
                        )}
                        <span className={`text-sm ${
                          holding.dayChange >= 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {holding.dayChange >= 0 ? '+' : ''}{holding.dayChange}%
                        </span>
                      </div>
                    </td>
                    <td className="text-center py-3 px-4">
                      <div className="flex items-center justify-center space-x-2">
                        <Button variant="outline" size="sm">Buy</Button>
                        <Button variant="outline" size="sm">Sell</Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Recent Transactions */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Transactions</CardTitle>
          <CardDescription>Your latest investment activity</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recentTransactions.map((transaction) => (
              <div key={transaction.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className={`p-2 rounded-full ${
                    transaction.type === 'buy'
                      ? 'bg-green-100 text-green-600'
                      : transaction.type === 'sell'
                      ? 'bg-red-100 text-red-600'
                      : 'bg-blue-100 text-blue-600'
                  }`}>
                    {transaction.type === 'buy' && (
                      <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                      </svg>
                    )}
                    {transaction.type === 'sell' && (
                      <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" />
                      </svg>
                    )}
                    {transaction.type === 'dividend' && (
                      <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
                      </svg>
                    )}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{transaction.investment}</p>
                    <p className="text-sm text-gray-600">{transaction.date}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-gray-900">
                    {transaction.type === 'buy' ? '-' : '+'}${transaction.amount.toLocaleString()}
                  </p>
                  <p className="text-sm text-gray-600">
                    {transaction.shares > 0 && `${transaction.shares} shares @ $${transaction.price}`}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default PortfolioPage;