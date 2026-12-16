# DataMind AI - Low-Level Design

## Backend Layers

- API routers
- Pydantic schemas
- Service layer
- Repository layer
- Database models
- Data processing engine
- Machine learning engine
- AI engine

## Frontend Layers

- Layouts
- Pages
- Components
- Hooks
- Services
- TypeScript interfaces

## Phase 2 API Endpoints

GET /
GET /api/v1/health

## Configuration

Environment variables are loaded using Pydantic Settings.
Secrets must not be committed to Git.

## Phase 3 Database Layer

- app/core/database.py: engine and session management
- app/models/: SQLAlchemy database entities
- app/repositories/: database access
- app/services/database_service.py: readiness checks
- alembic/: versioned database migrations

Additional API endpoints:

GET /api/v1/health/database
GET /api/v1/health/summary

## Phase 4 Authentication Components

- app/core/security.py
- app/core/dependencies.py
- app/core/create_superadmin.py
- app/models/refresh_session.py
- app/repositories/user_repository.py
- app/services/auth_service.py
- app/services/workspace_service.py
- app/api/v1/endpoints/auth.py
- app/api/v1/endpoints/users.py
- app/api/v1/endpoints/admin.py
- app/api/v1/endpoints/workspaces.py

Frontend:

- AuthContext
- AuthProvider
- ProtectedRoute
- LoginPage
- ForbiddenPage
- AdminPage
- UserMenu
- Axios authentication interceptors
