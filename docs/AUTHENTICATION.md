# DataMind AI - Authentication and RBAC

## Technologies

- FastAPI
- PyJWT
- Argon2id
- SQLAlchemy
- PostgreSQL
- React Context
- React Router
- Axios

## Authentication Design

JWT access tokens expire after 15 minutes.

Opaque refresh tokens expire after seven days.
Refresh tokens are stored as SHA-256 hashes in PostgreSQL.
The browser stores refresh tokens in HttpOnly cookies.

Access tokens are stored in React memory.

Refresh tokens rotate on use. Reuse of a consumed token
revokes its session family.

Logout revokes the refresh session family.
Protected requests verify that the session remains active.

## Roles

- USER
- ADMIN
- SUPERADMIN

Public registration always assigns USER.

Workspace permissions are independent of platform roles.

## Create Superadmin

From the backend directory:

    python -m app.core.seed
    python -m app.core.create_superadmin

## API Endpoints

POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
POST /api/v1/auth/logout
GET /api/v1/auth/me
GET /api/v1/users/me
PATCH /api/v1/users/me
GET /api/v1/workspaces
POST /api/v1/workspaces
GET /api/v1/workspaces/{workspace_id}
GET /api/v1/admin/users
GET /api/v1/admin/superadmin

## Database

Phase 4 adds the refresh_sessions table.

There are 14 application tables and one Alembic table.

## Integration Testing

Use the isolated datamind_ai_test database.

    $env:DB_NAME = "datamind_ai_test"
    $env:RUN_DB_INTEGRATION = "1"
    $env:RUN_AUTH_INTEGRATION = "1"
    python -m pytest

Restore development environment variables after testing.

## Production Hardening

Before public deployment:

- Enable HTTPS and secure cookies.
- Implement distributed login rate limiting.
- Add email verification and password recovery.
- Add account and session management.
- Implement refresh session cleanup.
- Add cross-tab refresh coordination.
- Add authentication audit logging.
- Review CSRF protections for deployment topology.
- Add security and concurrency tests.
- Review workspace authorization on every new endpoint.

Current administration is read-only.
Full user management and role assignment are not implemented.
