-- SurplusClaims Platform Database Initialization Script
-- This script creates the database and initial setup

-- Create database
CREATE DATABASE surplus_claims_platform;

-- Connect to the database
\c surplus_claims_platform;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- Create custom types
CREATE TYPE transaction_status_enum AS ENUM (
    'pending',
    'processing',
    'completed',
    'failed',
    'cancelled'
);

CREATE TYPE transaction_type_enum AS ENUM (
    'deposit',
    'withdrawal',
    'investment',
    'return',
    'fee',
    'refund'
);

CREATE TYPE investment_status_enum AS ENUM (
    'active',
    'completed',
    'cancelled',
    'suspended'
);

CREATE TYPE user_role_enum AS ENUM (
    'investor',
    'partner',
    'admin',
    'staff'
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_users_email ON authentication_user(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON authentication_user(is_active);
CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions_transaction(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions_transaction(status);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions_transaction(created_at);
CREATE INDEX IF NOT EXISTS idx_investments_user_id ON investments_investment(user_id);
CREATE INDEX IF NOT EXISTS idx_investments_status ON investments_investment(status);
CREATE INDEX IF NOT EXISTS idx_investments_created_at ON investments_investment(created_at);

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE surplus_claims_platform TO postgres;

-- Log initialization
\echo 'SurplusClaims Platform database initialized successfully';