"""Request-scoped AI telemetry context.

The API entrypoint binds the raw user question and a correlation ID before any
feature-specific routing, database filtering, or LLM call happens. This ensures
that even deterministic answers and early "no match" exits have a searchable
``AI_USER_QUESTION`` event in Vercel logs.
"""

import contextvars
import json
import uuid
from contextlib import contextmanager

from app.core.logging import get_logger

# Which app surface initiated the AI call: "storefront" | "support" | "admin" | "unknown"
AI_APP_CTX = contextvars.ContextVar("ai_app", default="unknown")

# The specific feature/intent, e.g. "support:order_lookup" or "support:ticket_summary"
AI_FEATURE_CTX = contextvars.ContextVar("ai_feature", default="unknown")

# One frontend interaction ID shared by every AI call made for that interaction.
AI_REQUEST_ID_CTX = contextvars.ContextVar("ai_request_id", default=None)

# The exact natural-language input supplied by the user (before any normalization).
AI_QUESTION_CTX = contextvars.ContextVar("ai_question", default="")

ai_logger = get_logger("ai_commerce.ai_requests")


def format_question_for_log(question: str | None) -> str:
    """Encode free-form text as one log-safe JSON value (newlines cannot forge log lines)."""
    return json.dumps(question, ensure_ascii=False) if question else "null"


@contextmanager
def ai_request_scope(
    *,
    app_name: str,
    feature: str,
    question: str,
    source: str,
):
    """Bind and reset AI telemetry for one user interaction.

    Resetting tokens in ``finally`` is important for synchronous FastAPI routes,
    which run in a reusable thread pool on Vercel and must not leak context into
    the next request handled by the same worker thread.
    """
    request_id = uuid.uuid4().hex[:12]
    clean_question = (question or "").strip()
    tokens = [
        (AI_APP_CTX, AI_APP_CTX.set(app_name)),
        (AI_FEATURE_CTX, AI_FEATURE_CTX.set(feature)),
        (AI_REQUEST_ID_CTX, AI_REQUEST_ID_CTX.set(request_id)),
        (AI_QUESTION_CTX, AI_QUESTION_CTX.set(clean_question)),
    ]
    ai_logger.info(
        "AI_USER_QUESTION request_id=%s feature=%s app=%s source=%s natural_question=%s",
        request_id,
        feature,
        app_name,
        source,
        format_question_for_log(clean_question),
    )
    try:
        yield request_id
    finally:
        for context_var, token in reversed(tokens):
            context_var.reset(token)
