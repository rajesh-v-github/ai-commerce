# SoranoGear AI Commerce & Support Platform

Full-stack AI-assisted electronics commerce storefront, customer support workspace, and admin operations suite powered by **FastAPI**, **React + Vite**, **Neon Serverless PostgreSQL**, and **Groq Cloud LLM** (with optional local Ollama support).

## Highlights

- **Public & Authenticated Storefront (`/`)** — Curated SoranoGear hardware catalog, persistent shopping cart, mock-payment checkout, order confirmation & status tracking, and AI shopping assistant.
- **Support Executive Workspace (`/support`)** — Customer ticket triage, threaded conversations, status/priority management, and AI-assisted reply drafting.
- **Admin Operations Suite (`/admin`)** — Revenue & fulfillment analytics, product inventory CRUD + studio image uploads, order lifecycle fulfillment, and customer directory management.
- **Neon Serverless PostgreSQL Ready** — Configured with `psycopg` v3, automatic TLS (`sslmode=require` on `*.neon.tech`), `NullPool` + `prepare_threshold=None` for PgBouncer pooled serverless connections, and `DATABASE_URL_UNPOOLED` support for direct Alembic schema migrations.
- **Groq Cloud LLM Integration** — Uses OpenAI-compatible `/chat/completions` (`https://api.groq.com/openai/v1`, `llama-3.3-70b-versatile`) in cloud/Vercel deployments and falls back smoothly to deterministic catalog responses when offline.

---

## Neon Cloud Setup (`super-boat-75697294`)

1. Authenticate Neon CLI locally and deploy declared Neon services (`neon.ts`):
   ```bash
   npm i -g neon@latest
   neon login
   neon init -y --org-id org-steep-queen-19800619 --project-id super-boat-75697294 --branch production --services postgres,auth,ai-gateway,object-storage,functions,realtime
   neon deploy
   ```
2. Retrieve your **Pooled** (`DATABASE_URL`) and **Direct** (`DATABASE_URL_UNPOOLED`) connection strings:
   ```bash
   neon connection-string production --project-id super-boat-75697294 --pooled
   neon connection-string production --project-id super-boat-75697294
   ```
   Or copy the pooled connection string directly from the [Neon Console](https://console.neon.tech/app/projects/super-boat-75697294?branchId=production) (**Connect** button → toggle **Connection pooling** on).

3. Provision schema + full initial dataset (accounts, 15 products, 30 orders with line items, and support tickets) using **any** of these methods:
   - **Automatic on Vercel Cold Start:** Set `DATABASE_URL` in Vercel Project Settings → Environment Variables and redeploy (`api/index.py` runs `provision_cloud_database(engine)` idempotently).
   - **Neon SQL Editor / `psql`:** Execute `backend/sql/neon_cloud_migration.sql` directly in the Neon Console SQL Editor.
   - **Python Bootstrap Module:**
     ```bash
     cd backend
     DATABASE_URL="<your-neon-pooled-or-direct-url>" JWT_SECRET_KEY="dev-secret" python -m app.database.bootstrap_dataset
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
# Edit backend/.env with JWT_SECRET_KEY, Neon DATABASE_URL (or sqlite:///./commerce.db), and Groq AI_FALLBACK_* keys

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

## Demo Accounts (Provisioned by `bootstrap_dataset` / `neon_cloud_migration.sql`)

| Role | Username | Password |
| :--- | :--- | :--- |
| Support / Admin Operations | `support1` | `Password123!` |
| Storefront Customers | `customer1` … `customer10` | `Password123!` |
