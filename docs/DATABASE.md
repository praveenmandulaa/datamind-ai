# DataMind AI - Database Design

## Database Technology

- PostgreSQL
- SQLAlchemy 2.0
- Psycopg 3
- Alembic
- UUID primary keys
- JSONB flexible metadata
- Connection pooling

## Database

Database name: datamind_ai_db
Application user: datamind_app
Default schema: public

Credentials are configured through backend/.env.

## Identity and Access

- users
- roles
- user_roles
- workspaces
- workspace_members

## Data Management

- datasets
- dataset_versions

## Machine Learning

- experiments
- ml_models
- model_versions
- predictions

## Forecasting

- forecasts
- forecast_points

## Migration Commands

From the backend directory:

    python -m alembic revision --autogenerate -m "description"
    python -m alembic upgrade head
    python -m alembic current
    python -m alembic history
    python -m alembic check

Review generated migrations before applying them.

Downgrade commands can remove tables and data.
Use only after reviewing the migration and taking backups.

## Seeding

    python -m app.core.seed

Default roles:

- USER
- ADMIN
- SUPERADMIN

## Database Health Endpoints

GET /api/v1/health/database
GET /api/v1/health/summary

## Integration Testing

    $env:RUN_DB_INTEGRATION = "1"
    python -m pytest

Current database integration tests are read-only.

## Security

- Never commit database passwords.
- Use dedicated database accounts.
- Validate workspace ownership and membership.
- Enforce permissions in application services.
- Use parameterized SQL queries.
- Back up databases before destructive migrations.

## Current Limitations

Authentication and workspace authorization are planned
for Phase 4.

Dataset storage, model training, predictions and forecasting
are not yet implemented.

Production database roles, isolated test databases,
backup automation and tenant isolation will be introduced
before production deployment.
