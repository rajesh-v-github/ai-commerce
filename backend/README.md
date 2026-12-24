# OfficeGear Backend (FastAPI + SQLAlchemy + Neon PostgreSQL + Groq LLM)

## Overview

FastAPI backend providing JWT authentication, role-based access control, storefront catalog & checkout APIs, support ticketing, admin analytics, and AI assistant/copilot endpoints.

## Database Architecture (Neon Serverless PostgreSQL)

- **Driver:** `psycopg[binary]` (`postgresql+psycopg://`)
- **Serverless Connection Pooling:** Automatically selects SQLAlchemy `NullPool` with `prepare_threshold=None` when connected to Neon `-pooler` endpoints or running on Vercel Serverless (`VERCEL=1`), and enforces `sslmode=require` on `*.neon.tech` hosts.
- **Schema Migrations:** Managed via Alembic (`alembic upgrade head`). Set `DATABASE_URL_UNPOOLED` to run migrations over Neon's direct connection while keeping `DATABASE_URL` pointed at the `-pooler` endpoint for runtime traffic.
- **Idempotent Dataset Provisioning:**
  - Module: `python -m app.database.bootstrap_dataset`
  - SQL Script: `backend/sql/neon_cloud_migration.sql`
  - The Python module requires distinct `DEMO_CUSTOMER_PASSWORD` and `DEMO_SUPPORT_PASSWORD` environment variables only when creating demo users in an empty database. The SQL file is a historical snapshot with pre-generated user hashes and does not use those variables.
  - Legacy SQLite-to-PostgreSQL migration utility: `python migrate_sqlite_to_postgres.py --source ./commerce.db --target "$DATABASE_URL"`

## AI Assistant Configuration (Groq Cloud + Ollama)

On Vercel (`VERCEL=1`), the service skips `localhost` Ollama probes and calls the configured OpenAI-compatible cloud endpoint directly:

```env
AI_FALLBACK_BASE_URL=https://api.groq.com/openai/v1
AI_FALLBACK_API_KEY=<your-groq-api-key>
AI_FALLBACK_MODEL=qwen/qwen3.8-27b
```

## Running Tests

```bash
JWT_SECRET_KEY="test-secret-key" pytest -v
```
