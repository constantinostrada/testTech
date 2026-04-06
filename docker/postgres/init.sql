-- =============================================================================
-- TechStack — PostgreSQL Initialization Script
-- Runs once on first container start.
-- =============================================================================

-- Enable useful extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "citext";

-- (Alembic will handle all table creation via migrations)
