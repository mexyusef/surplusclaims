import React, { useState } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import {
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  DocumentArrowDownIcon,
  CalendarIcon,
  FunnelIcon,
} from '@heroicons/react/24/outline';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const AnalyticsPage: React.FC = () => {
  const [selectedPeriod, setSelectedPeriod] = useState('1y');
  const [selectedMetric, setSelectedMetric] = useState('all');

  const periods = [
    { id: '1m', name: '1 Month' },
    { id: '3m', name: '3 Months' },
    { id: '6m', name: '6 Months' },
    { id: '1y', name: '1 Year' },
    { id: 'all', name: 'All Time' },
  ];

  const metrics = [
    { id: 'all', name: 'All Metrics' },
    { id: 'returns', name: 'Returns' },
    { id: 'growth', name: 'Growth' },
    { id: 'risk', name: 'Risk Analysis' },
    { id: 'allocation', name: 'Asset Allocation' },
  ];

  // Performance data for line chart
  const performanceData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    datasets: [
      {
        label: 'Portfolio Value',
        data: [100000, 102500, 105000, 103000, 108000, 112000, 115000, 118000, 120000, 122000, 123000, 125430],
        borderColor: 'rgb(34, 197, 94)',
        backgroundColor: 'rgba(34, 197, 94, 0.1)',
        tension: 0.4,
      },
      {
        label: 'S&P 500 Benchmark',
        data: [100000, 101000, 103000, 104000, 106000, 108000, 109000, 111000, 112000, 113000, 114000, 115000],
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.4,
      },
    ],
  };

  // Returns data for bar chart
  const returnsData = {
    labels: ['Equity', 'Bonds', 'Real Estate', 'Commodities', 'Crypto'],
    datasets: [
      {
        label: 'Monthly Returns %',
        data: [2.8, 0.6, 1.2, 1.8, 4.2],
        backgroundColor: [
          'rgba(34, 197, 94, 0.8)',
          'rgba(59, 130, 246, 0.8)',
          'rgba(168, 85, 247, 0.8)',
          'rgba(251, 146, 60, 0.8)',
          'rgba(250, 204, 21, 0.8)',
        ],
        borderColor: [
          'rgb(34, 197, 94)',
          'rgb(59, 130, 246)',
          'rgb(168, 85, 247)',
          'rgb(251, 146, 60)',
          'rgb(250, 204, 21)',
        ],
        borderWidth: 1,
      },
    ],
  };

  // Asset allocation data for doughnut chart
  const allocationData = {
    labels: ['Equity Funds', 'Bonds', 'Real Estate', 'Commodities', 'Cryptocurrency'],
    datasets: [
      {
        data: [49.7, 20.0, 15.0, 10.0, 5.3],
        backgroundColor: [
          'rgba(34, 197, 94, 0.8)',
          'rgba(59, 130, 246, 0.8)',
          'rgba(168, 85, 247, 0.8)',
          'rgba(251, 146, 60, 0.8)',
          'rgba(250, 204, 21, 0.8)',
        ],
        borderColor: [
          'rgb(34, 197, 94)',
          'rgb(59, 130, 246)',
          'rgb(168, 85, 247)',
          'rgb(251, 146, 60)',
          'rgb(250, 204, 21)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const keyMetrics = [
    {
      title: 'Total Return',
      value: '25.43%',
      change: '+2.3%',
      trend: 'up',
      description: 'Since inception',
    },
    {
      title: 'Annualized Return',
      value: '12.8%',
      change: '+0.8%',
      trend: 'up',
      description: 'Past 12 months',
    },
    {
      title: 'Sharpe Ratio',
      value: '1.85',
      change: '+0.12',
      trend: 'up',
      description: 'Risk-adjusted returns',
    },
    {
      title: 'Max Drawdown',
      value: '-8.2%',
      change: '-1.1%',
      trend: 'down',
      description: 'Worst loss period',
    },
    {
      title: 'Volatility',
      value: '12.4%',
      change: '-0.5%',
      trend: 'down',
      description: 'Standard deviation',
    },
    {
      title: 'Beta',
      value: '0.82',
      change: '0.00',
      trend: 'neutral',
      description: 'Market correlation',
    },
  ];

  const topPerformers = [
    { name: 'Tech Innovation Portfolio', return: '32.1%', value: '$31,417' },
    { name: 'Digital Gold Reserve', return: '18.0%', value: '$14,356' },
    { name: 'Green Energy Future Fund', return: '20.1%', value: '$15,360' },
    { name: 'Stable Government Bonds', return: '4.2%', value: '$50,600' },
  ];

  const insights = [
    {
      type: 'success',
      title: 'Strong Performance',
      description: 'Your portfolio has outperformed the S&P 500 by 10.43% this year.',
      actionable: true,
    },
    {
      type: 'warning',
      title: 'Concentration Risk',
      description: 'Equity funds represent 49.7% of your portfolio. Consider diversifying.',
      actionable: true,
    },
    {
      type: 'info',
      title: 'Market Opportunity',
      description: 'Real estate sector is showing strong growth potential this quarter.',
      actionable: false,
    },
  ];

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top' as const,
      },
    },
    scales: {
      y: {
        beginAtZero: false,
        ticks: {
          callback: function(value: any) {
            return '$' + value.toLocaleString();
          }
        }
      }
    },
  };

  const getInsightColor = (type: string) => {
    switch (type) {
      case 'success': return 'bg-green-100 text-green-800 border-green-200';
      case 'warning': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'info': return 'bg-blue-100 text-blue-800 border-blue-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Analytics & Reports</h1>
          <p className="text-gray-600 mt-2">Comprehensive performance analysis and insights</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="flex items-center space-x-2">
            <CalendarIcon className="h-4 w-4" />
            <span>Schedule Report</span>
          </Button>
          <Button className="flex items-center space-x-2">
            <DocumentArrowDownIcon className="h-4 w-4" />
            <span>Export PDF</span>
          </Button>
        </div>
      </div>

      {/* Period and Metric Filters */}
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Analysis Period</h3>
              <p className="text-sm text-gray-600">Select timeframe for detailed analysis</p>
            </div>
            <div className="flex flex-wrap gap-2">
              {periods.map((period) => (
                <button
                  key={period.id}
                  onClick={() => setSelectedPeriod(period.id)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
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
        </CardContent>
      </Card>

      {/* Metrics Selector */}
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-col space-y-4">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Performance Metrics</h3>
              <p className="text-sm text-gray-600">Select which metrics to display</p>
            </div>
            <div className="flex flex-wrap gap-2">
              {metrics.map((metric) => (
                <button
                  key={metric.id}
                  onClick={() => setSelectedMetric(metric.id)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                    selectedMetric === metric.id
                      ? 'bg-green-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {metric.name}
                </button>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Key Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-6">
        {keyMetrics.map((metric, index) => (
          <Card key={index}>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">{metric.title}</p>
                  <p className="text-2xl font-bold text-gray-900 mt-1">{metric.value}</p>
                  <div className="flex items-center space-x-1 mt-2">
                    {metric.trend === 'up' && (
                      <ArrowTrendingUpIcon className="h-4 w-4 text-green-600" />
                    )}
                    {metric.trend === 'down' && (
                      <ArrowTrendingDownIcon className="h-4 w-4 text-red-600" />
                    )}
                    <span className={`text-sm ${
                      metric.trend === 'up' ? 'text-green-600' :
                      metric.trend === 'down' ? 'text-red-600' : 'text-gray-600'
                    }`}>
                      {metric.change}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 mt-1">{metric.description}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Performance Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Portfolio Performance</CardTitle>
            <CardDescription>Portfolio value vs S&P 500 benchmark</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <Line data={performanceData} options={chartOptions} />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Asset Allocation</CardTitle>
            <CardDescription>Current distribution across asset classes</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80 flex items-center justify-center">
              <Doughnut
                data={allocationData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: {
                    legend: {
                      position: 'right' as const,
                    },
                  },
                }}
              />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Monthly Returns Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Monthly Returns by Asset Class</CardTitle>
          <CardDescription>Average monthly performance over selected period</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="h-80">
            <Bar data={returnsData} options={chartOptions} />
          </div>
        </CardContent>
      </Card>

      {/* Top Performers and Insights */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Top Performers</CardTitle>
            <CardDescription>Your best performing investments</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {topPerformers.map((performer, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium text-gray-900">{performer.name}</p>
                    <p className="text-sm text-gray-600">{performer.value}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-lg font-semibold text-green-600">{performer.return}</p>
                    <p className="text-xs text-gray-500">Total return</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>AI Insights</CardTitle>
            <CardDescription>Personalized recommendations based on your portfolio</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {insights.map((insight, index) => (
                <div
                  key={index}
                  className={`p-4 rounded-lg border ${getInsightColor(insight.type)}`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h4 className="font-medium">{insight.title}</h4>
                      <p className="text-sm mt-1">{insight.description}</p>
                    </div>
                  </div>
                  {insight.actionable && (
                    <Button variant="outline" size="sm" className="mt-3">
                      Take Action
                    </Button>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Report Generation */}
      <Card>
        <CardHeader>
          <CardTitle>Generate Custom Reports</CardTitle>
          <CardDescription>Create detailed reports for tax, compliance, or personal analysis</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-24">
              <DocumentArrowDownIcon className="h-6 w-6" />
              <span>Tax Report</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-24">
              <DocumentArrowDownIcon className="h-6 w-6" />
              <span>Performance Summary</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-24">
              <DocumentArrowDownIcon className="h-6 w-6" />
              <span>Risk Analysis</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-24">
              <FunnelIcon className="h-6 w-6" />
              <span>Custom Report</span>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default AnalyticsPage;