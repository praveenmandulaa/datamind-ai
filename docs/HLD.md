# DataMind AI - High-Level Design

## Architecture

Modular monolith with React frontend and FastAPI backend.

## Components

1. React frontend
2. FastAPI REST API
3. PostgreSQL database
4. Data processing engine
5. Machine learning engine
6. Generative AI engine
7. Redis and Celery workers
8. MLflow model tracking

## Communication

React communicates with FastAPI using versioned REST APIs.

## Deployment

Local development followed by Docker Compose
and cloud deployment.

## Current Status

Frontend and FastAPI foundation implemented.
Remaining components are planned.

## Phase 3 Implementation

PostgreSQL database integration is implemented through
SQLAlchemy, Psycopg and Alembic.

The schema includes identity, workspace, dataset,
machine learning and forecasting entities.

## Phase 4 Authentication Architecture

React authentication context manages access tokens in memory.
FastAPI validates JWTs and active PostgreSQL sessions.

Refresh sessions use opaque rotating tokens stored in
HttpOnly cookies, with token hashes persisted in PostgreSQL.

Role-based dependencies and workspace membership checks
enforce authorization.
