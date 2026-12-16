# DataMind AI

Intelligent Business Analytics and Machine Learning Platform.

## Overview

DataMind AI is a full-stack application designed to transform
business data into actionable insights, machine learning
predictions and AI-powered business intelligence.

## Technology Stack

- Python 3.13
- FastAPI
- React
- TypeScript
- Vite
- Tailwind CSS
- TanStack Query
- Recharts
- PostgreSQL (planned)
- Scikit-learn (planned)
- XGBoost (planned)
- MLflow (planned)
- Docker (planned)

## Project Structure

- backend: FastAPI backend
- frontend: React application
- data: Business datasets
- artifacts: Machine learning artifacts
- notebooks: Data science experiments
- docs: Technical documentation
- infrastructure: Deployment configuration
- scripts: Automation scripts

## Backend Setup

From the project root:

    cd backend
    py -3.13 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    Copy-Item .env.example .env
    python -m uvicorn app.main:app --reload

## Frontend Setup

From the project root in another terminal:

    cd frontend
    npm ci
    Copy-Item .env.example .env
    npm run dev

Install dependencies only when setting up the project
or when dependency versions change.

Do not run npm ci while Vite is running.

## Application URLs

- Frontend: http://127.0.0.1:5173
- Backend: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/api/v1/health

## Backend Testing

    cd backend
    .\.venv\Scripts\Activate.ps1
    python -m pytest
    python -m pytest --cov=app

## Frontend Testing

    cd frontend
    npm run lint
    npm run build

## Development Status

Phase 2: Application Foundation.

Database integration, authentication, machine learning,
generative AI and deployment will be implemented
in subsequent phases.

The dashboard currently uses illustrative sample data.
