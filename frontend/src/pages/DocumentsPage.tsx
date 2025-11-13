import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import {
  DocumentTextIcon,
  ArrowDownTrayIcon,
  FunnelIcon,
  MagnifyingGlassIcon,
  CalendarIcon,
  EyeIcon,
  TrashIcon,
  DocumentDuplicateIcon,
  CloudArrowUpIcon,
} from '@heroicons/react/24/outline';

const DocumentsPage: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedPeriod, setSelectedPeriod] = useState('all');

  const categories = [
    { id: 'all', name: 'All Documents', count: 45 },
    { id: 'tax', name: 'Tax Documents', count: 8 },
    { id: 'statements', name: 'Account Statements', count: 12 },
    { id: 'contracts', name: 'Contracts', count: 6 },
    { id: 'reports', name: 'Reports', count: 9 },
    { id: 'legal', name: 'Legal Documents', count: 5 },
    { id: 'other', name: 'Other', count: 5 },
  ];

  const periods = [
    { id: 'all', name: 'All Time' },
    { id: '2024', name: '2024' },
    { id: '2023', name: '2023' },
    { id: '2022', name: '2022' },
  ];

  const documents = [
    {
      id: 1,
      name: '2023 Tax Summary',
      category: 'tax',
      type: 'PDF',
      size: '2.4 MB',
      uploadDate: '2024-01-15',
      description: 'Annual tax summary for all investments',
      status: 'verified',
      downloadable: true,
    },
    {
      id: 2,
      name: 'Q4 2023 Portfolio Statement',
      category: 'statements',
      type: 'PDF',
      size: '1.8 MB',
      uploadDate: '2024-01-10',
      description: 'Quarterly portfolio performance statement',
      status: 'verified',
      downloadable: true,
    },
    {
      id: 3,
      name: 'Investment Agreement - Tech Fund',
      category: 'contracts',
      type: 'PDF',
      size: '856 KB',
      uploadDate: '2023-12-20',
      description: 'Terms and conditions for Tech Innovation Portfolio',
      status: 'verified',
      downloadable: true,
    },
    {
      id: 4,
      name: 'KYC Documentation',
      category: 'legal',
      type: 'ZIP',
      size: '3.2 MB',
      uploadDate: '2023-11-15',
      description: 'Know Your Customer verification documents',
      status: 'verified',
      downloadable: false,
    },
    {
      id: 5,
      name: 'Risk Assessment Report',
      category: 'reports',
      type: 'PDF',
      size: '1.2 MB',
      uploadDate: '2023-10-30',
      description: 'Personal risk tolerance assessment',
      status: 'pending',
      downloadable: true,
    },
    {
      id: 6,
      name: 'Monthly Statement - November 2023',
      category: 'statements',
      type: 'PDF',
      size: '524 KB',
      uploadDate: '2023-12-01',
      description: 'Monthly account statement and transaction history',
      status: 'verified',
      downloadable: true,
    },
    {
      id: 7,
      name: 'Dividend Income Report',
      category: 'tax',
      type: 'Excel',
      size: '156 KB',
      uploadDate: '2024-01-12',
      description: 'Detailed dividend and interest income report',
      status: 'verified',
      downloadable: true,
    },
    {
      id: 8,
      name: 'Insurance Policy Documents',
      category: 'legal',
      type: 'PDF',
      size: '2.1 MB',
      uploadDate: '2023-09-15',
      description: 'Portfolio insurance coverage details',
      status: 'verified',
      downloadable: true,
    },
  ];

  const filteredDocuments = documents.filter(doc => {
    const matchesSearch = doc.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      doc.description.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || doc.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'verified':
        return 'bg-green-100 text-green-800';
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'expired':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case 'pdf':
        return (
          <div className="h-10 w-10 rounded-lg bg-red-100 flex items-center justify-center">
            <DocumentTextIcon className="h-5 w-5 text-red-600" />
          </div>
        );
      case 'excel':
        return (
          <div className="h-10 w-10 rounded-lg bg-green-100 flex items-center justify-center">
            <span className="text-green-600 font-bold text-xs">XLS</span>
          </div>
        );
      case 'zip':
        return (
          <div className="h-10 w-10 rounded-lg bg-blue-100 flex items-center justify-center">
            <span className="text-blue-600 font-bold text-xs">ZIP</span>
          </div>
        );
      default:
        return (
          <div className="h-10 w-10 rounded-lg bg-gray-100 flex items-center justify-center">
            <DocumentTextIcon className="h-5 w-5 text-gray-600" />
          </div>
        );
    }
  };

  const documentStats = {
    total: 45,
    verified: 38,
    pending: 5,
    expired: 2,
    totalSize: '124.8 MB',
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Documents</h1>
          <p className="text-gray-600 mt-2">Manage and access your investment documents</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="flex items-center space-x-2">
            <DocumentDuplicateIcon className="h-4 w-4" />
            <span>Request Documents</span>
          </Button>
          <Button className="flex items-center space-x-2">
            <CloudArrowUpIcon className="h-4 w-4" />
            <span>Upload Document</span>
          </Button>
        </div>
      </div>

      {/* Document Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Documents</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{documentStats.total}</p>
                <p className="text-sm text-gray-600 mt-2">All categories</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-blue-100 flex items-center justify-center">
                <DocumentTextIcon className="h-6 w-6 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Verified</p>
                <p className="text-2xl font-bold text-green-600 mt-1">{documentStats.verified}</p>
                <p className="text-sm text-green-600 mt-2">Valid documents</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-green-100 flex items-center justify-center">
                <span className="text-green-600 font-bold">✓</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Pending</p>
                <p className="text-2xl font-bold text-yellow-600 mt-1">{documentStats.pending}</p>
                <p className="text-sm text-yellow-600 mt-2">In review</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-yellow-100 flex items-center justify-center">
                <span className="text-yellow-600 font-bold">⏱</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Expired</p>
                <p className="text-2xl font-bold text-red-600 mt-1">{documentStats.expired}</p>
                <p className="text-sm text-red-600 mt-2">Need update</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-red-100 flex items-center justify-center">
                <span className="text-red-600 font-bold">!</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Size</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{documentStats.totalSize}</p>
                <p className="text-sm text-gray-600 mt-2">Storage used</p>
              </div>
              <div className="h-12 w-12 rounded-lg bg-purple-100 flex items-center justify-center">
                <span className="text-purple-600 font-bold">💾</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters and Search */}
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                <Input
                  type="text"
                  placeholder="Search documents..."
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

          <div className="flex flex-wrap gap-2 mt-4">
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

      {/* Documents List */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Document Library</CardTitle>
              <CardDescription>Your investment documents and records</CardDescription>
            </div>
            <Button variant="outline" className="flex items-center space-x-2">
              <FunnelIcon className="h-4 w-4" />
              <span>Advanced Filters</span>
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-1">
            {filteredDocuments.map((document) => (
              <div
                key={document.id}
                className="flex items-center justify-between p-4 hover:bg-gray-50 rounded-lg transition-colors"
              >
                <div className="flex items-center space-x-4">
                  {getTypeIcon(document.type)}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-3">
                      <p className="font-medium text-gray-900 truncate">{document.name}</p>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(document.status)}`}>
                        {document.status}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">{document.description}</p>
                    <div className="flex items-center space-x-4 mt-2">
                      <p className="text-xs text-gray-500 flex items-center space-x-1">
                        <CalendarIcon className="h-3 w-3" />
                        <span>{document.uploadDate}</span>
                      </p>
                      <p className="text-xs text-gray-500">{document.size}</p>
                      <p className="text-xs text-gray-500">{document.type}</p>
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={!document.downloadable}
                    className="flex items-center space-x-1"
                  >
                    <EyeIcon className="h-4 w-4" />
                    <span>View</span>
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={!document.downloadable}
                    className="flex items-center space-x-1"
                  >
                    <ArrowDownTrayIcon className="h-4 w-4" />
                    <span>Download</span>
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    className="flex items-center space-x-1 text-red-600 hover:text-red-700"
                  >
                    <TrashIcon className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            ))}
          </div>

          {filteredDocuments.length === 0 && (
            <div className="text-center py-12">
              <DocumentTextIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-sm font-medium text-gray-900 mb-2">No documents found</h3>
              <p className="text-sm text-gray-500">
                Try adjusting your search or filter criteria
              </p>
            </div>
          )}

          {filteredDocuments.length > 0 && (
            <div className="flex items-center justify-between mt-6 pt-4 border-t border-gray-200">
              <p className="text-sm text-gray-600">
                Showing {filteredDocuments.length} of {documents.length} documents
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

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Document Requests</CardTitle>
          <CardDescription>Request official documents and reports</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <DocumentTextIcon className="h-6 w-6" />
              <span>Tax Documents</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <DocumentTextIcon className="h-6 w-6" />
              <span>Account Statements</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <DocumentTextIcon className="h-6 w-6" />
              <span>Performance Reports</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <DocumentTextIcon className="h-6 w-6" />
              <span>Legal Documents</span>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default DocumentsPage;