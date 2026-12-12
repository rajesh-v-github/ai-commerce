# 2026-12-12 — Groq Fallback Model Sync (`llama-3.3-70b-versatile` → `qwen/qwen3.8-27b`)

## Summary

Groq retired the `llama-3.3-70b-versatile` model from this account's available catalog. Live
calls returned `404 model_not_found`, which broke the cloud AI fallback — the **only** AI path
available inside Vercel serverless, where local Ollama is unreachable. The production
`AI_FALLBACK_MODEL` environment variable on Vercel was updated to `qwen/qwen3.8-27b` and the
production deployment was redeployed.

This change syncs the repository documentation and example config to the model that is actually live.

## Changes

- `README.md` — Groq Cloud LLM Integration bullet now references `qwen/qwen3.8-27b`.
- `.env.example` — `AI_FALLBACK_MODEL` default set to `qwen/qwen3.8-27b`.
- `backend/README.md` — `AI_FALLBACK_MODEL` example set to `qwen/qwen3.8-27b`.

## Verification

- Live Groq call with `llama-3.3-70b-versatile` → `404 model_not_found`.
- Live Groq call with `qwen/qwen3.8-27b` → `200` with a clean chat response.
- Backend e2e suite (`JWT_SECRET_KEY="test-secret-key" pytest -v`): **63 passed** across
  Storefront (`/`), Support (`/support`), and Admin (`/admin`) flows.

## Notes

- `release-notes/2026-12-02-vercel-neon-groq-cloud-deployment.md` is intentionally left
  unchanged as a historical record of that release.
- Python 3.13 emits `datetime.utcnow()` deprecation warnings in a few service modules; these are
  non-fatal (all tests pass) and are candidates for a follow-up hygiene cleanup.
