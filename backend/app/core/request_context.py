"""Request-scoped AI telemetry context.

These context variables are set at the API/agent dispatch boundary (the Support
Copilot and the Admin AI endpoints) so that the low-level AI call sites
(``ask_llm`` / ``generate_product_description`` / ``_call_fallback_provider``) can
enrich their logs with *which* storefront/support/admin feature triggered the call
without having to thread extra parameters through every tool function.
"""

import contextvars

# Which app surface initiated the AI call: "storefront" | "support" | "admin" | "unknown"
AI_APP_CTX = contextvars.ContextVar("ai_app", default="unknown")

# The specific feature/intent, e.g. "storefront:order_lookup" or "support:ticket_summary"
AI_FEATURE_CTX = contextvars.ContextVar("ai_feature", default="unknown")
