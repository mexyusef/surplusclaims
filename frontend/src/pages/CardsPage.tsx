import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import Button from '../components/ui/Button';
import {
  CreditCardIcon,
  PlusIcon,
  EyeIcon,
  EyeSlashIcon,
  ArrowPathIcon,
  DocumentTextIcon,
  ShieldCheckIcon,
} from '@heroicons/react/24/outline';

const CardsPage: React.FC = () => {
  const [showBalances, setShowBalances] = useState(false);
  const [selectedCard, setSelectedCard] = useState<string | null>(null);

  const cards = [
    {
      id: '1',
      type: 'physical',
      brand: 'Visa',
      lastFour: '4532',
      name: 'John Doe',
      balance: 25430.50,
      available: 25430.50,
      status: 'active',
      expires: '12/25',
      color: 'from-blue-600 to-blue-800',
      isDefault: true,
    },
    {
      id: '2',
      type: 'virtual',
      brand: 'Mastercard',
      lastFour: '7891',
      name: 'John Doe',
      balance: 8750.00,
      available: 8750.00,
      status: 'active',
      expires: '09/24',
      color: 'from-purple-600 to-purple-800',
      isDefault: false,
    },
    {
      id: '3',
      type: 'physical',
      brand: 'Visa',
      lastFour: '2345',
      name: 'John Doe',
      balance: 0.00,
      available: 0.00,
      status: 'inactive',
      expires: '06/26',
      color: 'from-gray-600 to-gray-800',
      isDefault: false,
    },
  ];

  const recentTransactions = [
    {
      id: 1,
      cardId: '1',
      description: 'Green Energy Future Fund',
      amount: -5000,
      date: '2024-01-15',
      status: 'completed',
      category: 'investment',
    },
    {
      id: 2,
      cardId: '1',
      description: 'Deposit from Bank Account',
      amount: 10000,
      date: '2024-01-14',
      status: 'completed',
      category: 'deposit',
    },
    {
      id: 3,
      cardId: '2',
      description: 'Digital Gold Purchase',
      amount: -1500,
      date: '2024-01-13',
      status: 'pending',
      category: 'investment',
    },
    {
      id: 4,
      cardId: '1',
      description: 'Tech Innovation Portfolio',
      amount: -3000,
      date: '2024-01-12',
      status: 'completed',
      category: 'investment',
    },
  ];

  const cardSettings = {
    onlinePayments: true,
    internationalTransactions: true,
    contactlessPayments: true,
    atmWithdrawals: true,
    autoReload: false,
    spendingLimit: 10000,
  };

  const handleCardAction = (cardId: string, action: string) => {
    setSelectedCard(cardId);
    // Handle card actions (freeze, replace, etc.)
  };

  const formatBalance = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  const getCardBrandIcon = (brand: string) => {
    switch (brand.toLowerCase()) {
      case 'visa':
        return (
          <div className="h-8 w-12 bg-blue-600 rounded flex items-center justify-center">
            <span className="text-white font-bold text-xs">VISA</span>
          </div>
        );
      case 'mastercard':
        return (
          <div className="h-8 w-12 bg-red-600 rounded flex items-center justify-center">
            <span className="text-white font-bold text-xs">MC</span>
          </div>
        );
      default:
        return (
          <div className="h-8 w-12 bg-gray-600 rounded flex items-center justify-center">
            <CreditCardIcon className="h-4 w-4 text-white" />
          </div>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Cards & Banking</h1>
          <p className="text-gray-600 mt-2">Manage your investment cards and payment methods</p>
        </div>
        <div className="flex space-x-3">
          <Button variant="outline" className="flex items-center space-x-2">
            <DocumentTextIcon className="h-4 w-4" />
            <span>Statements</span>
          </Button>
          <Button className="flex items-center space-x-2">
            <PlusIcon className="h-4 w-4" />
            <span>New Card</span>
          </Button>
        </div>
      </div>

      {/* Card Balance Toggle */}
      <Card>
        <CardContent className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Total Balance</h3>
              <p className="text-sm text-gray-600">Across all active cards</p>
            </div>
            <div className="text-right">
              <p className="text-2xl font-bold text-gray-900">
                {showBalances ? formatBalance(34180.50) : '••••••••'}
              </p>
              <button
                onClick={() => setShowBalances(!showBalances)}
                className="flex items-center space-x-1 text-sm text-gray-600 hover:text-gray-900"
              >
                {showBalances ? (
                  <EyeSlashIcon className="h-4 w-4" />
                ) : (
                  <EyeIcon className="h-4 w-4" />
                )}
                <span>{showBalances ? 'Hide' : 'Show'} balances</span>
              </button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {cards.map((card) => (
          <Card
            key={card.id}
            className={`relative overflow-hidden cursor-pointer transition-all ${
              selectedCard === card.id
                ? 'ring-2 ring-green-500 shadow-lg'
                : 'hover:shadow-md'
            }`}
            onClick={() => setSelectedCard(card.id)}
          >
            <div className={`absolute inset-0 bg-gradient-to-br ${card.color} opacity-10`}></div>
            <CardContent className="p-6 relative">
              <div className="flex items-center justify-between mb-4">
                {getCardBrandIcon(card.brand)}
                <div className="flex items-center space-x-2">
                  {card.isDefault && (
                    <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                      Default
                    </span>
                  )}
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    card.status === 'active'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}>
                    {card.status}
                  </span>
                </div>
              </div>

              <div className="space-y-4">
                <div>
                  <p className="text-sm text-gray-600">Balance</p>
                  <p className="text-xl font-bold text-gray-900">
                    {showBalances ? formatBalance(card.balance) : '••••••'}
                  </p>
                </div>

                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Available</span>
                    <span className="text-sm font-medium">
                      {showBalances ? formatBalance(card.available) : '••••'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Card Number</span>
                    <span className="text-sm font-medium">•••• •••• •••• {card.lastFour}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Expires</span>
                    <span className="text-sm font-medium">{card.expires}</span>
                  </div>
                </div>

                <div className="flex space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    className="flex-1"
                    onClick={() => handleCardAction(card.id, 'details')}
                  >
                    Details
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    className="flex-1"
                    onClick={() => handleCardAction(card.id, 'settings')}
                  >
                    Settings
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Card Settings */}
      <Card>
        <CardHeader>
          <CardTitle>Card Settings</CardTitle>
          <CardDescription>Manage your card preferences and security</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-4">
              <h4 className="font-medium text-gray-900">Security Features</h4>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">Online Payments</p>
                    <p className="text-sm text-gray-600">Allow online transactions</p>
                  </div>
                  <button className="relative inline-flex h-6 w-11 items-center rounded-full bg-green-600">
                    <span className="inline-block h-4 w-4 transform rounded-full bg-white translate-x-6"></span>
                  </button>
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">International Transactions</p>
                    <p className="text-sm text-gray-600">Allow transactions outside your country</p>
                  </div>
                  <button className="relative inline-flex h-6 w-11 items-center rounded-full bg-green-600">
                    <span className="inline-block h-4 w-4 transform rounded-full bg-white translate-x-6"></span>
                  </button>
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">Contactless Payments</p>
                    <p className="text-sm text-gray-600">Enable tap-to-pay</p>
                  </div>
                  <button className="relative inline-flex h-6 w-11 items-center rounded-full bg-green-600">
                    <span className="inline-block h-4 w-4 transform rounded-full bg-white translate-x-6"></span>
                  </button>
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <h4 className="font-medium text-gray-900">Spending Controls</h4>
              <div className="space-y-3">
                <div>
                  <label className="text-sm font-medium text-gray-700">Monthly Spending Limit</label>
                  <div className="mt-1">
                    <div className="flex items-center space-x-2">
                      <input
                        type="number"
                        value={cardSettings.spendingLimit}
                        className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                        readOnly
                      />
                      <Button variant="outline" size="sm">Edit</Button>
                    </div>
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">Auto Reload</p>
                    <p className="text-sm text-gray-600">Automatically reload when balance is low</p>
                  </div>
                  <button className="relative inline-flex h-6 w-11 items-center rounded-full bg-gray-200">
                    <span className="inline-block h-4 w-4 transform rounded-full bg-white translate-x-1"></span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Recent Transactions */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Recent Transactions</CardTitle>
              <CardDescription>Latest card transactions and activities</CardDescription>
            </div>
            <Button variant="outline" className="flex items-center space-x-2">
              <ArrowPathIcon className="h-4 w-4" />
              <span>View All</span>
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-1">
            {recentTransactions.map((transaction) => (
              <div
                key={transaction.id}
                className="flex items-center justify-between p-4 hover:bg-gray-50 rounded-lg transition-colors"
              >
                <div className="flex items-center space-x-4">
                  <div className="h-10 w-10 rounded-full bg-gray-100 flex items-center justify-center">
                    <CreditCardIcon className="h-5 w-5 text-gray-600" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{transaction.description}</p>
                    <div className="flex items-center space-x-4 mt-1">
                      <p className="text-sm text-gray-600">{transaction.date}</p>
                      <p className="text-sm text-gray-600">Card ending in {cards.find(c => c.id === transaction.cardId)?.lastFour}</p>
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        transaction.status === 'completed'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {transaction.status}
                      </span>
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <p className={`text-lg font-semibold ${
                    transaction.amount > 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {transaction.amount > 0 ? '+' : ''}{formatBalance(transaction.amount)}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Common card management tasks</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <PlusIcon className="h-6 w-6" />
              <span>Request New Card</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <ShieldCheckIcon className="h-6 w-6" />
              <span>Freeze Card</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <ArrowPathIcon className="h-6 w-6" />
              <span>Replace Card</span>
            </Button>
            <Button variant="outline" className="flex flex-col items-center space-y-2 h-20">
              <DocumentTextIcon className="h-6 w-6" />
              <span>Download Statements</span>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default CardsPage;