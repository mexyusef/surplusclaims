import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import {
  ArrowDownCircleIcon,
  ArrowUpCircleIcon,
  MagnifyingGlassIcon,
  FunnelIcon,
  ArrowPathIcon,
  DocumentArrowDownIcon,
} from '@heroicons/react/24/outline';

const TransactionsPage: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('all');
  const [selectedPeriod, setSelectedPeriod] = useState('30d');

  const filters = [
    { id: 'all', name: 'All Transactions', count: 342 },
    { id: 'deposits', name: 'Deposits', count: 89 },
    { id: 'withdrawals', name: 'Withdrawals', count: 23 },
    { id: 'investments', name: 'Investments', count: 156 },
    { id: 'returns', name: 'Returns & Dividends', count: 45 },
    { id: 'fees', name: 'Fees', count: 29 },
  ];

  const periods = [
    { id: '7d', name: 'Last 7 days' },
    { id: '30d', name: 'Last 30 days' },
    { id: '90d', name: 'Last 3 months' },
    { id: '1y', name: 'Last year' },
    { id: 'all', name: 'All time' },
  ];

  const transactionSummary = {
    totalTransactions: 342,
    totalDeposits: 125000,
    totalWithdrawals: 15420,
    totalInvested: 98750,
    totalReturns: 8320,
    netCashFlow: 109580,
  };

  const transactions = [
    {
      id: 1,
      type: 'deposit',
      status: 'completed',
      description: 'Bank Transfer - ****4532',
      amount: 5000,
      date: '2024-01-15',
      time: '14:32',
      investment: null,
      fees: 0,
      balance: 125430.50,
    },
    {
      id: 2,
      type: 'investment',
      status: 'completed',
      description: 'Green Energy Future Fund',
      amount: -5000,
      date: '2024-01-15',
      time: '14:45',
      investment: 'Green Energy Future Fund',
      fees: 25,
      balance: 120405.50,
    },
    {
      id: 3,
      type: 'return',
      status: 'completed',
      description: 'Dividend Payment - Tech Innovation',
      amount: 125.50,
      date: '2024-01-14',
      time: '09:15',
      investment: 'Tech Innovation Portfolio',
      fees: 0,
      balance: 125430.50,
    },
    {
      id: 4,
      type: 'withdrawal',
      status: 'completed',
      description: 'Bank Transfer - ****7891',
      amount: -2000,
      date: '2024-01-13',
      time: '11:20',
      investment: null,
      fees: 15,
      balance: 125305.00,
    },
    {
      id: 5,
      type: 'investment',
      status: 'pending',
      description: 'Digital Gold Reserve',
      amount: -1500,
      date: '2024-01-16',
      time: '16:00',
      investment: 'Digital Gold Reserve',
      fees: 7.50,
      balance: 123805.00,
    },
    {
      id: 6,
      type: 'return',
      status: 'completed',
      description: 'Monthly Interest - Stable Bonds',
      amount: 89.25,
      date: '2024-01-12',
      time: '00:00',
      investment: 'Stable Government Bonds',
      fees: 0,
      balance: 127305.00,
    },
    {
      id: 7,
      type: 'deposit',
      status: 'completed',
      description: 'Wire Transfer - ****8564',
      amount: 10000,
      date: '2024-01-11',
      time: '10:15',
      investment: null,
      fees: 35,
      balance: 127215.75,
    },
    {
      id: 8,
      type: 'investment',
      status: 'failed',
      description: 'Urban Real Estate Trust',
      amount: -3000,
      date: '2024-01-10',
      time: '15:30',
      investment: 'Urban Real Estate Trust',
      fees: 0,
      balance: 117250.75,
    },
  ];

  const filteredTransactions = transactions.filter(transaction => {
    const matchesSearch = transaction.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (transaction.investment && transaction.investment.toLowerCase().includes(searchTerm.toLowerCase()));
    const matchesFilter = selectedFilter === 'all' || transaction.type === selectedFilter;
    return matchesSearch && matchesFilter;
  });

  const getTransactionIcon = (type: string) => {
    switch (type) {
      case 'deposit':
        return <ArrowDownCircleIcon className="h-5 w-5 text-green-600" />;
      case 'withdrawal':
        return <ArrowUpCircleIcon className="h-5 w-5 text-red-600" />;
      case 'investment':
        return <ArrowUpCircleIcon className="h-5 w-5 text-blue-600" />;
      case 'return':
        return <ArrowDownCircleIcon className="h-5 w-5 text-green-600" />;
      case 'fees':
        return <ArrowUpCircleIcon className="h-5 w-5 text-orange-600" />;
      default:
        return <ArrowPathIcon className="h-5 w-5 text-gray-600" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const formatAmount = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Transactions</h1>
          <p className="text-gray-600 mt-2">Track your deposits, investments, and returns</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="flex items-center space-x-2">
            <DocumentArrowDownIcon className="h-4 w-4" />
            <span>Export</span>
          </Button>
          <Button className="flex items-center space-x-2">
            <ArrowDownCircleIcon className="h-4 w-4" />
            <span>Deposit Funds</span>
          </Button>
        </div>
      </div>

      {/* Transaction Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Transactions</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{transactionSummary.totalTransactions}</p>
                <p className="text-sm text-green-600 mt-2">This period</p>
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
                <p className="text-sm font-medium text-gray-600">Total Deposits</p>
                <p className="text-2xl font-bold text-green-600 mt-1">
                  {formatAmount(transactionSummary.totalDeposits)}
                </p>
                <p className="text-sm text-gray-600 mt-2">Lifetime</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-green-100 flex items-center justify-center">
                <ArrowDownCircleIcon className="h-6 w-6 text-green-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Withdrawn</p>
                <p className="text-2xl font-bold text-red-600 mt-1">
                  {formatAmount(transactionSummary.totalWithdrawals)}
                </p>
                <p className="text-sm text-gray-600 mt-2">Lifetime</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-red-100 flex items-center justify-center">
                <ArrowUpCircleIcon className="h-6 w-6 text-red-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Invested</p>
                <p className="text-2xl font-bold text-blue-600 mt-1">
                  {formatAmount(transactionSummary.totalInvested)}
                </p>
                <p className="text-sm text-gray-600 mt-2">Active</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-blue-100 flex items-center justify-center">
                <span className="text-blue-600 font-bold">💼</span>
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
                  {formatAmount(transactionSummary.totalReturns)}
                </p>
                <p className="text-sm text-gray-600 mt-2">Earned</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-purple-100 flex items-center justify-center">
                <span className="text-purple-600 font-bold">💰</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Net Cash Flow</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  {formatAmount(transactionSummary.netCashFlow)}
                </p>
                <p className="text-sm text-green-600 mt-2">Positive</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-orange-100 flex items-center justify-center">
                <span className="text-orange-600 font-bold">📈</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters and Search */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Transaction History</CardTitle>
              <CardDescription>View and filter your transaction history</CardDescription>
            </div>
            <Button variant="outline" className="flex items-center space-x-2">
              <FunnelIcon className="h-4 w-4" />
              <span>Advanced Filters</span>
            </Button>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                <Input
                  type="text"
                  placeholder="Search transactions..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <div className="flex space-x-2">
              {periods.map((period) => (
                <button
                  key={period.id}
                  onClick={() => setSelectedPeriod(period.id)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all whitespace-nowrap ${
                    selectedPeriod === period.id
                      ? 'bg-green-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {period.name}
                </button>
              ))}
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {filters.map((filter) => (
              <button
                key={filter.id}
                onClick={() => setSelectedFilter(filter.id)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                  selectedFilter === filter.id
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {filter.name} ({filter.count})
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Transactions List */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Transactions</CardTitle>
          <CardDescription>Your latest financial activities</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-1">
            {filteredTransactions.map((transaction) => (
              <div
                key={transaction.id}
                className="flex items-center justify-between p-4 hover:bg-gray-50 rounded-lg transition-colors"
              >
                <div className="flex items-center space-x-4">
                  <div className="flex-shrink-0">
                    {getTransactionIcon(transaction.type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-3">
                      <p className="text-sm font-medium text-gray-900 truncate">
                        {transaction.description}
                      </p>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(transaction.status)}`}>
                        {transaction.status}
                      </span>
                    </div>
                    {transaction.investment && (
                      <p className="text-sm text-gray-600">{transaction.investment}</p>
                    )}
                    <div className="flex items-center space-x-4 mt-1">
                      <p className="text-xs text-gray-500">
                        {transaction.date} at {transaction.time}
                      </p>
                      {transaction.fees > 0 && (
                        <p className="text-xs text-orange-600">
                          Fee: {formatAmount(transaction.fees)}
                        </p>
                      )}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <p className={`text-lg font-semibold ${
                    transaction.amount > 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {formatAmount(transaction.amount)}
                  </p>
                  <p className="text-xs text-gray-500">
                    Balance: {formatAmount(transaction.balance)}
                  </p>
                </div>
              </div>
            ))}
          </div>

          {filteredTransactions.length === 0 && (
            <div className="text-center py-12">
              <div className="mx-auto h-12 w-12 rounded-lg bg-gray-100 flex items-center justify-center mb-4">
                <DocumentArrowDownIcon className="h-6 w-6 text-gray-400" />
              </div>
              <h3 className="text-sm font-medium text-gray-900 mb-2">No transactions found</h3>
              <p className="text-sm text-gray-500">
                Try adjusting your search or filter criteria
              </p>
            </div>
          )}

          {filteredTransactions.length > 0 && (
            <div className="flex items-center justify-between mt-6 pt-4 border-t border-gray-200">
              <p className="text-sm text-gray-600">
                Showing {filteredTransactions.length} of {transactions.length} transactions
              </p>
              <div className="flex space-x-2">
                <Button variant="outline" size="sm" disabled>
                  Previous
                </Button>
                <Button variant="outline" size="sm">
                  Next
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default TransactionsPage;