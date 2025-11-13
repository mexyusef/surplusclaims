import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import {
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  MagnifyingGlassIcon,
  FunnelIcon,
  StarIcon,
} from '@heroicons/react/24/outline';

const InvestmentsPage: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');

  const categories = [
    { id: 'all', name: 'All Investments', count: 156 },
    { id: 'equity', name: 'Equity Funds', count: 45 },
    { id: 'bonds', name: 'Bonds', count: 32 },
    { id: 'realestate', name: 'Real Estate', count: 28 },
    { id: 'commodities', name: 'Commodities', count: 19 },
    { id: 'crypto', name: 'Cryptocurrency', count: 32 },
  ];

  const investments = [
    {
      id: 1,
      name: 'Green Energy Future Fund',
      category: 'Equity',
      risk: 'Medium',
      minInvestment: 1000,
      expectedReturn: '12-15%',
      performance: '+18.2%',
      trending: 'up',
      description: 'Invest in renewable energy projects worldwide',
      rating: 4.8,
      investors: 1234,
    },
    {
      id: 2,
      name: 'Tech Innovation Portfolio',
      category: 'Equity',
      risk: 'High',
      minInvestment: 5000,
      expectedReturn: '20-25%',
      performance: '+32.1%',
      trending: 'up',
      description: 'High-growth technology companies and startups',
      rating: 4.6,
      investors: 892,
    },
    {
      id: 3,
      name: 'Stable Government Bonds',
      category: 'Bonds',
      risk: 'Low',
      minInvestment: 500,
      expectedReturn: '3-5%',
      performance: '+4.2%',
      trending: 'up',
      description: 'Government-backed securities with stable returns',
      rating: 4.9,
      investors: 3421,
    },
    {
      id: 4,
      name: 'Urban Real Estate Trust',
      category: 'Real Estate',
      risk: 'Medium',
      minInvestment: 2500,
      expectedReturn: '8-12%',
      performance: '-2.3%',
      trending: 'down',
      description: 'Commercial and residential properties in prime locations',
      rating: 4.4,
      investors: 2156,
    },
    {
      id: 5,
      name: 'Digital Gold Reserve',
      category: 'Commodities',
      risk: 'Low',
      minInvestment: 100,
      expectedReturn: '6-10%',
      performance: '+8.7%',
      trending: 'up',
      description: 'Digital representation of physical gold holdings',
      rating: 4.7,
      investors: 1893,
    },
  ];

  const filteredInvestments = investments.filter(investment =>
    investment.name.toLowerCase().includes(searchTerm.toLowerCase()) &&
    (selectedCategory === 'all' || investment.category.toLowerCase().includes(selectedCategory))
  );

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'Low': return 'bg-green-100 text-green-800';
      case 'Medium': return 'bg-yellow-100 text-yellow-800';
      case 'High': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Investment Opportunities</h1>
        <p className="text-gray-600 mt-2">Explore and invest in curated opportunities</p>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Opportunities</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">156</p>
                <p className="text-sm text-green-600 mt-2">+12 this month</p>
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
                <p className="text-sm font-medium text-gray-600">Avg. Return Rate</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">12.8%</p>
                <p className="text-sm text-green-600 mt-2">+2.3% vs last quarter</p>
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
                <p className="text-sm font-medium text-gray-600">Total Invested</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">$2.4M</p>
                <p className="text-sm text-green-600 mt-2">Across 156 funds</p>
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
                <p className="text-sm font-medium text-gray-600">Active Investors</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">8,432</p>
                <p className="text-sm text-green-600 mt-2">+524 this month</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-orange-100 flex items-center justify-center">
                <span className="text-orange-600 font-bold">👥</span>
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
              <CardTitle>Investment Search</CardTitle>
              <CardDescription>Find the perfect investment opportunities</CardDescription>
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
                  placeholder="Search investments..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {categories.map((category) => (
              <button
                key={category.id}
                onClick={() => setSelectedCategory(category.id)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                  selectedCategory === category.id
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {category.name} ({category.count})
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Investment List */}
      <div className="space-y-4">
        {filteredInvestments.map((investment) => (
          <Card key={investment.id} className="hover:shadow-lg transition-shadow cursor-pointer">
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <h3 className="text-lg font-semibold text-gray-900">{investment.name}</h3>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getRiskColor(investment.risk)}`}>
                      {investment.risk} Risk
                    </span>
                    <div className="flex items-center space-x-1">
                      <StarIcon className="h-4 w-4 text-yellow-400 fill-current" />
                      <span className="text-sm text-gray-600">{investment.rating}</span>
                    </div>
                  </div>

                  <p className="text-gray-600 mb-4">{investment.description}</p>

                  <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                    <div>
                      <p className="text-xs text-gray-500">Category</p>
                      <p className="text-sm font-medium text-gray-900">{investment.category}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Min. Investment</p>
                      <p className="text-sm font-medium text-gray-900">${investment.minInvestment.toLocaleString()}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Expected Return</p>
                      <p className="text-sm font-medium text-gray-900">{investment.expectedReturn}</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Performance</p>
                      <div className="flex items-center space-x-1">
                        {investment.trending === 'up' ? (
                          <ArrowTrendingUpIcon className="h-4 w-4 text-green-600" />
                        ) : (
                          <ArrowTrendingDownIcon className="h-4 w-4 text-red-600" />
                        )}
                        <span className={`text-sm font-medium ${
                          investment.trending === 'up' ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {investment.performance}
                        </span>
                      </div>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Investors</p>
                      <p className="text-sm font-medium text-gray-900">{investment.investors.toLocaleString()}</p>
                    </div>
                  </div>
                </div>

                <div className="ml-6 flex flex-col space-y-2">
                  <Button className="whitespace-nowrap">
                    Invest Now
                  </Button>
                  <Button variant="outline" className="whitespace-nowrap">
                    Learn More
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default InvestmentsPage;