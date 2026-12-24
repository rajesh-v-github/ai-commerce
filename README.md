# OfficeGear AI Commerce & Support Platform

Full-stack AI-assisted electronics commerce storefront, customer support workspace, and admin operations suite powered by **FastAPI**, **React + Vite**, **Neon Serverless PostgreSQL**, and **Groq Cloud LLM** (with optional local Ollama support).

## Highlights

- **Public & Authenticated Storefront (`/`)** — Curated OfficeGear hardware catalog, persistent shopping cart, mock-payment checkout, order confirmation & status tracking, and AI shopping assistant.
- **Support Executive Workspace (`/support`)** — Customer ticket triage, threaded conversations, status/priority management, and AI-assisted reply drafting.
- **Admin Operations Suite (`/admin`)** — Revenue & fulfillment analytics, product inventory CRUD + studio image uploads, order lifecycle fulfillment, and customer directory management.
- **Neon Serverless PostgreSQL Ready** — Configured with `psycopg` v3, automatic TLS (`sslmode=require` on `*.neon.tech`), `NullPool` + `prepare_threshold=None` for PgBouncer pooled serverless connections, and `DATABASE_URL_UNPOOLED` support for direct Alembic schema migrations.
- **Groq Cloud LLM Integration** — Uses OpenAI-compatible `/chat/completions` (`https://api.groq.com/openai/v1`, `qwen/qwen3.8-27b`) in cloud/Vercel deployments and falls back smoothly to deterministic catalog responses when offline.

---

## Neon Cloud Setup (`super-boat-75697294`)

1. Install root Neon config dependencies, sign in with Neon CLI, and deploy declared Neon services (`neon.ts`):
   ```bash
   npm i -g neon@latest --allow-scripts=esbuild
   npm install
   neon login
   npm run neon:deploy
   ```
2. Retrieve your **Pooled** (`DATABASE_URL`) and **Direct** (`DATABASE_URL_UNPOOLED`) connection strings:
   ```bash
   neon connection-string production --project-id super-boat-75697294 --pooled
   neon connection-string production --project-id super-boat-75697294
   ```
   Or copy the pooled connection string directly from the [Neon Console](https://console.neon.tech/app/projects/super-boat-75697294?branchId=production) (**Connect** button → toggle **Connection pooling** on).

3. Provision schema + full initial dataset (accounts, 15 products, 30 orders with line items, and support tickets) using **any** of these methods:
   - **Automatic on Vercel Cold Start:** Set `DATABASE_URL`, `JWT_SECRET_KEY`, `DEMO_CUSTOMER_PASSWORD`, and `DEMO_SUPPORT_PASSWORD` in Vercel Project Settings → Environment Variables, then redeploy. The demo password variables are needed only when the database has no users; use different values for customer and support accounts.
   - **Neon SQL Editor / `psql`:** `backend/sql/neon_cloud_migration.sql` is a historical snapshot containing pre-generated demo-user password hashes. It does not read environment variables; use the Python bootstrap for a new deployment that should use your configured passwords.
   - **Python Bootstrap Module:**
     ```bash
     cd backend
     python -m app.database.bootstrap_dataset
     ```

---

## Local Development

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp ../.env.example .env
# Set JWT_SECRET_KEY, DATABASE_URL, and Groq AI_FALLBACK_* keys in backend/.env.
# Before bootstrapping an empty database, also set distinct DEMO_CUSTOMER_PASSWORD
# and DEMO_SUPPORT_PASSWORD values.

alembic upgrade head
python -m app.database.bootstrap_dataset
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (React + Vite)

```bash
npm install
npm --prefix frontend install
npm run build
npm --prefix frontend run dev
```

### 3. Running Tests

```bash
cd backend
JWT_SECRET_KEY="test-secret-key" pytest -v
```

---

## Demo Accounts

The Python bootstrap creates customer and support demo accounts only when the database has no users. Their passwords must be supplied through `DEMO_CUSTOMER_PASSWORD` and `DEMO_SUPPORT_PASSWORD`; the project does not publish demo passwords.
