from fastapi import APIRouter

from app.core.config import settings
from app.database.db import engine

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    dialect = engine.dialect.name
    host = (engine.url.host or "").lower()
    database = "neon_postgresql" if host.endswith(".neon.tech") else dialect
    ai_provider = (
        "groq_openai_compatible"
        if bool(
            (settings.AI_FALLBACK_BASE_URL or "").strip()
            and (settings.AI_FALLBACK_API_KEY or "").strip()
        )
        else "ollama_or_deterministic"
    )
    return {
        "status": "ok",
        "database": database,
        "ai_provider": ai_provider,
    }
