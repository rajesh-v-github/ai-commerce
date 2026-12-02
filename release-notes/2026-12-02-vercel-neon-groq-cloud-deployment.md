# Unified Vercel Deployment, Neon Serverless PostgreSQL & Groq Cloud AI Migration — 2026-12-02

## Summary

This release transitions **SoranoGear** _(powered by SoranoTech)_ from a local-only SQLite + Ollama setup to a production cloud architecture running on **Vercel**, **Neon Serverless PostgreSQL**, and **Groq Cloud AI (`llama-3.3-70b-versatile`)**, while preserving full local development compatibility:

1. **Unified Full-Stack Cloud Deployment & Git Auto-Deploy (`vercel.json`, `api/index.py`)** serving the Storefront (`/`), Admin Command Center (`/admin`), Support Workspace (`/support`), and FastAPI backend (`/api/*`, `/api/docs`) under a single Vercel project with automatic GitHub CI/CD on pushes to `main`.
2. **Neon Serverless PostgreSQL Architecture & Consolidated Cloud Bootstrap (`db.py`, `bootstrap_dataset.py`, `neon_cloud_migration.sql`)** with serverless connection-pooler best practices, automatic non-zero order reconciliation, PostgreSQL user-to-order auto-sync triggers, and complete removal of legacy standalone `seed_*.py` scripts.
3. **Groq Cloud LLM Integration & Precision Prompt Upgrades (`ollama_service.py`, `tools.py`)** powering Support Copilot Order Lookup, Product Lookup, Product Recommendations, Ticket Triage, Ticket Summaries, Reply Drafting, and Admin AI Copywriting in the cloud, paired with updated Storefront and Support UI refinements.

No database dumps containing credentials, `.env` files, or API keys are committed to the repository.

---

## What Changed

### 1. Unified Full-Stack Vercel Deployment & API Documentation

- **Single-Origin SPA + Serverless FastAPI Routing (`vercel.json`, `api/index.py`, `package.json`, `requirements.txt`):**
  - Configured Vercel to build the React + Vite frontend (`frontend/dist`) and route all `/api/*` requests to the Python serverless ASGI entrypoint (`api/index.py`) while serving client-side routes (`/`, `/admin`, `/support`, `/login`, `/cart`, `/checkout`) via `index.html`.
  - Configured Vercel GitHub integration on `main` so every pushed commit builds and promotes to Production automatically.
  - Hardened serverless cold-start environment handling (`UPLOAD_DIR=/tmp/uploads`, safe quote/whitespace normalization on environment variables, and pre-import database reachability checks).
- **Interactive FastAPI Documentation on Cloud (`backend/app/main.py`):**
  - Exposed Swagger UI at `/api/docs`, ReDoc at `/api/redoc`, and the OpenAPI schema at `/api/openapi.json` so interactive API documentation works seamlessly alongside the React SPA on Vercel and locally.
- **Local Development & Tunnel Proxy Port Alignment (`frontend/vite.config.js`, `backend/app/core/config.py`, `TEMPORARY-SHARING.md`):**
  - Added port `5714` alongside `5174` in Vite and FastAPI CORS defaults (`*.vercel.app` and `*.e2b.app` regex support included) for smooth local and tunnel testing.

### 2. Neon Serverless PostgreSQL Remodeling & Legacy Seeder Retirement

- **Serverless PostgreSQL Engine Best Practices (`backend/app/database/db.py`, `backend/app/core/config.py`, `backend/migrations/env.py`):**
  - Standardized PostgreSQL URL normalization on `postgresql+psycopg://` (Psycopg 3), automatically enforcing `sslmode=require` on `*.neon.tech` hosts, escaping special characters in credentials, and stripping unsupported ORM query parameters (`pgbouncer`, `connection_limit`, `pool_timeout`, `schema`).
  - Enabled SQLAlchemy `NullPool` with `prepare_threshold=None` automatically on Vercel Serverless (`VERCEL=1`) and Neon PgBouncer `-pooler` endpoints to prevent connection exhaustion and prepared-statement collisions.
  - Added `DATABASE_URL_UNPOOLED` support in Alembic (`migrations/env.py`) for running direct schema migrations alongside pooled runtime traffic.
- **Consolidated Cloud Dataset Bootstrap & Non-Zero Order Reconciliation (`backend/app/database/bootstrap_dataset.py`, `backend/sql/neon_cloud_migration.sql`):**
  - Preserved 100% of baseline accounts, 15 SoranoGear hardware products (`SG-*` SKUs and studio assets), 30 historical orders (`ORD-001`–`ORD-030`), and 24 support tickets in `app.database.bootstrap_dataset` (`provision_cloud_database()`) and an idempotent SQL migration script (`backend/sql/neon_cloud_migration.sql`) with PostgreSQL `SERIAL` sequence synchronization.
  - Added `reconcile_missing_order_items()` to ensure every historical order has realistic `OrderItem` rows, accurate GST/subtotal/total calculations (eliminating `₹0.00` order totals), and `OrderStatusHistory` entries, using lock-free `ALTER TABLE IF EXISTS ... ADD COLUMN IF NOT EXISTS` statements on PostgreSQL.
  - Deleted all standalone legacy seeder scripts (`backend/seed_users.py`, `backend/seed_prodcuts.py`, `backend/seed_orders_and_tickets.py`) and replaced `test_demo_order_seeding.py` with `test_order_item_reconciliation.py`.
- **Neon CLI Project Configuration (`.neon`, `neon.ts`, `neon-functions/hello/index.mjs`):**
  - Linked project configuration (`neon:plan` and `neon:deploy` scripts) and switched the Neon Edge health function to unbundled ESM (`bundler: "none"`) so `neon deploy` runs cleanly on Windows without requiring native `esbuild` postinstall scripts.
- **Database Auto-Sync Trigger (`users` → `orders`):**
  - Configured PostgreSQL trigger `trg_sync_order_customer_fields` in Neon so updates to `users.username`, `users.full_name`, or `users.email` automatically propagate to `orders.customer_name`, `orders.shipping_full_name`, and `orders.shipping_email`.

### 3. Groq Cloud AI Integration & Prompt Reasoning Improvements

- **Groq OpenAI-Compatible Cloud Inference (`backend/app/services/ollama_service.py`):**
  - Configured cloud LLM routing (`AI_FALLBACK_BASE_URL=https://api.groq.com/openai/v1`, `AI_FALLBACK_MODEL=llama-3.3-70b-versatile`) with structured JSON mode (`response_format={"type": "json_object"}`) and automatic `<think>` tag stripping.
  - Bypassed `localhost` Ollama connection attempts when running inside Vercel Serverless (`VERCEL=1`), routing directly to Groq Cloud while retaining deterministic catalog/order fallbacks if external AI is ever unreachable.
- **Higher-Precision Support Copilot Prompts (`backend/app/agents/tools.py`):**
  - Added chronological rank badges (`LATEST / MOST RECENT ORDER`, `OLDEST / FIRST ORDER`), strict single-order count enforcement, and sharper category/product-type disambiguation across Order Lookup, Product Lookup, and Product Recommendations.
- **Cloud Health Telemetry (`backend/app/api/health.py`):**
  - Extended `GET /api/health` to report non-sensitive `database` (`neon_postgresql` / `postgresql` / `sqlite`) and `ai_provider` (`groq_openai_compatible` / `ollama_or_deterministic`) status alongside `status: "ok"`.

### 4. Storefront, Authentication & Support Workspace UI Polish

- **Storefront User Greeting (`frontend/src/storefront/StorefrontLayout.jsx`):**
  - Updated the signed-in header greeting to display the user's `full_name` (falling back to `username` only when `full_name` is unset).
- **Login Form Placeholder Clarity (`frontend/src/storefront/StoreAuthPage.jsx`):**
  - Refined login input placeholder text to reflect username and email sign-in support across accounts.
- **Updated Support AI Assistant Captions (`frontend/src/pages/CopilotPage.jsx`):**
  - Replaced legacy _"generated by Ollama LLM"_ captions across Order Lookup, Product Lookup, and Product Recommendations with updated cloud LLM attribution.

---

## Verification Summary

- **Backend Automated Test Suite (`pytest -v`):** **63 passed** (including Neon pooled URL normalization, `sslmode=require` & `NullPool` verification, cloud dataset bootstrap & non-zero order reconciliation, checkout concurrency, RBAC enforcement, admin KPIs, and Support Copilot relevance/metric tests).
- **Frontend Static Analysis & Production Build:**
  - `npm --prefix frontend run lint` — **0 errors, 0 warnings**
  - `npm run build` — **Succeeded cleanly**
- **Live Cloud Verification (`https://soranogear-ai-commerce.vercel.app`):**
  - `GET /api/health` returned `{"status": "ok", "database": "neon_postgresql", "ai_provider": "groq_openai_compatible"}`.
  - `GET /api/docs` served the interactive FastAPI Swagger UI.
  - Verified live Storefront (`/product/*`, `/cart`, `/checkout`), Admin Command Center (`/admin`), Support Workspace (`/support` Copilot lookups & recommendations via Groq `llama-3.3-70b-versatile`), and non-zero historical order confirmations (`ORD-001`, `ORD-002`) backed by Neon Serverless PostgreSQL.
