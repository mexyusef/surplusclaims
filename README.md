# Surplus Claims Platform

<p align="center">
  <img src="images/logo.png" alt="Surplus Claims Logo" width="200"/>
</p>

[![GitHub license](https://img.shields.io/github/license/mexyusef/surplusclaims)](https://github.com/mexyusef/surplusclaims/blob/main/LICENSE)
[![GitHub issues](https://img.shields.io/github/issues/mexyusef/surplusclaims)](https://github.com/mexyusef/surplusclaims/issues)
[![GitHub forks](https://img.shields.io/github/forks/mexyusef/surplusclaims)](https://github.com/mexyusef/surplusclaims/network)
[![GitHub stars](https://img.shields.io/github/stars/mexyusef/surplusclaims)](https://github.com/mexyusef/surplusclaims/stargazers)

## Overview

The Surplus Claims Platform is an enterprise-grade investment platform built with a Django backend and React frontend. It provides a comprehensive solution for managing investment portfolios, claims processing, and financial analytics with a modern, responsive user interface.

## Screenshots

![Screenshot 1](images/screenshot1.png)

![Screenshot 2](images/screenshot2.png)

## Features

- **Modern Fullstack Architecture**: Django REST Framework backend with React frontend
- **Real-time Analytics**: Interactive charts and financial dashboards
- **Secure Authentication**: JWT-based authentication with role-based access control
- **API-First Design**: Well-documented RESTful APIs
- **Responsive UI**: Mobile-friendly interface built with Tailwind CSS
- **Database Integration**: PostgreSQL with optimized queries and caching
- **Asynchronous Processing**: Background task processing with Celery and Redis
- **File Management**: Secure file uploads and storage with AWS S3 integration

## Tech Stack

### Backend
- **Framework**: Django 4.2.7
- **API**: Django REST Framework
- **Authentication**: SimpleJWT
- **Database**: PostgreSQL (with psycopg2-binary)
- **Async Processing**: Celery & Redis
- **File Storage**: AWS S3 with boto3
- **Caching**: Redis
- **Testing**: Pytest & Factory Boy

### Frontend
- **Framework**: React 18.2.0
- **Router**: React Router DOM
- **Styling**: Tailwind CSS with Tailwind Merge and Clsx
- **Charts**: Chart.js & React Chart.js 2
- **API Client**: TanStack Query (React Query)
- **Icons**: Heroicons
- **Language**: TypeScript

### Development & DevOps
- **Build Tool**: Bun for JavaScript/TypeScript
- **Containerization**: Docker & Docker Compose
- **Database**: PostgreSQL
- **Version Control**: Git & GitHub

## Project Structure

```
surplus-claims-platform/
├── backend/                 # Django backend
│   ├── config/              # Django settings and configuration
│   ├── apps/                # Custom Django apps
│   ├── requirements/        # Python dependencies
│   └── manage.py
├── frontend/                # React frontend
│   ├── src/                 # Source code
│   ├── public/              # Public assets
│   └── package.json
├── database/                # Database related files
├── docker-compose.yml       # Docker configuration
├── .env.example             # Environment variables template
└── ...
```

## Getting Started

### Prerequisites

- **Python**: 3.8+
- **Node.js**: 16+
- **Bun**: Latest version
- **PostgreSQL**: 12+
- **Redis**: Latest version
- **Docker & Docker Compose** (optional)

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/mexyusef/surplusclaims.git
cd surplus-claims-platform
```

2. **Set up environment variables**

```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Install dependencies**

```bash
# Install both frontend and backend dependencies
npm run install:all
```

4. **Backend Setup**

```bash
cd backend
python manage.py migrate
python manage.py createsuperuser
```

5. **Frontend Setup**

```bash
cd frontend
bun install
```

### Running the Application

#### Quick Start (Recommended)

```bash
# Run both frontend and backend simultaneously
npm start
```

The application will be available at:
- **Frontend**: http://localhost:9999
- **Backend**: http://localhost:8000
- **API**: http://localhost:8000/api
- **Admin**: http://localhost:8000/admin

#### Alternative Start Methods

**Development Mode**:
```bash
npm run dev
```

**Using Batch Scripts (Windows)**:
```bash
# Simple start
start.bat

# Advanced start with logging
start-advanced.bat

# Development start
dev.bat
```

**Using PowerShell (Windows)**:
```powershell
.\start.ps1
```

**Manual Start**:
```bash
# Terminal 1 (Backend)
cd backend
python manage.py runserver 8000

# Terminal 2 (Frontend)
cd frontend
bun start
```

### Docker Setup

If you prefer using Docker:

```bash
# Start the entire stack with Docker Compose
docker-compose up -d
```

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Backend Settings
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=False
DATABASE_URL=postgresql://user:password@localhost:5432/surplus_claims
REDIS_URL=redis://localhost:6379/0

# Frontend Settings
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000

# AWS S3 Settings (optional)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
```

### Database Configuration

The application uses PostgreSQL with the following default configuration:
- **Database**: `surplus_claims`
- **User**: `surplus_user`
- **Port**: `5432`

Run migrations after setting up the database:

```bash
cd backend
python manage.py migrate
```

## Testing

### Backend Testing

```bash
cd backend
pytest  # Run all tests
pytest -v  # Verbose output
pytest tests/test_api/  # Run specific tests
```

### Frontend Testing

```bash
cd frontend
bun test
```

## Deployment

### Production Build

1. **Build the frontend**:

```bash
cd frontend
bun run build
```

2. **Deploy the backend**:

```bash
cd backend
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Docker Deployment

For production deployment with Docker:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a pull request

### Development Guidelines

- Follow PEP 8 for Python code
- Use TypeScript for type safety
- Write unit tests for new features
- Document API endpoints with DRF Spectacular
- Follow accessibility best practices in frontend code

## Issues

If you encounter any issues, please create an issue in the GitHub repository with:
- Detailed description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Environment information (OS, browser, versions)

## License

MIT

## Support

For support, please open an issue in the GitHub repository or contact yusef314159@gmail.com.
