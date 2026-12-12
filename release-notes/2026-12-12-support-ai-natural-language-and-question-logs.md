# Support AI Assistant Natural-Language Understanding & Raw Question Logs — 2026-12-12

## Root Cause

The reported Qwen issue occurred before Qwen was called. For:

> List out all the wireless products from your database

the catalog pre-filter produced `{wireless, database}` and required every term to match a product. Because `database` is a data-source word rather than a product attribute, the shortlist became empty and the function returned a deterministic "no match" response before `ask_llm()` emitted `AI_CALL_START` or `AI_REQUEST_PROMPT`.

The working question in the supplied Vercel log proves the model path itself was healthy: Groq returned HTTP 200 and all five wireless/Bluetooth products. The missing model log for the paraphrase was a symptom of the early backend exit.

## Changes

### 1. Raw natural-language question telemetry at the API boundary

- Every `/api/copilot/assistant` request now emits `AI_USER_QUESTION` before feature routing, deterministic filtering, or early returns.
- The unchanged natural-language question is JSON-escaped onto one log line, preserving quotes/Unicode while preventing multiline log forging.
- The same `request_id` is propagated through `AI_CALL_START`, `AI_REQUEST_START`, `AI_REQUEST_PROMPT`, `AI_REQUEST_DONE`, and `AI_REQUEST_OUTPUT` for every model call in that frontend interaction.
- `AI_CALL_START` also includes `natural_question=...` directly.
- `AI_DATA_CONTEXT` records the database resource, retrieval strategy, live row count, and number of rows supplied to the prompt.
- Context variables are reset in `finally` so Vercel's reusable serverless worker threads cannot leak a previous user's question into another request.
- Support-screen requests are now correctly labeled `app=support` and `feature=support:<feature>` rather than `app=storefront`.
- Legacy Copilot and Ticket Summary entrypoints use the same request-scoped telemetry.

Illustrative Vercel log sequence (prompt line abridged):

```text
AI_USER_QUESTION request_id=5bef83265ea0 feature=support:product_recommendation app=support source=ai_assistant natural_question="List out all the wireless products from your database"
AI_DATA_CONTEXT request_id=5bef83265ea0 feature=support:product_recommendation app=support resource=products retrieval=lexical_shortlist database_rows=15 prompt_rows=5
AI_CALL_START request_id=5bef83265ea0 feature=support:product_recommendation app=support provider_path=ask_llm json_mode=True natural_question="List out all the wireless products from your database"
AI_REQUEST_START request_id=5bef83265ea0 feature=support:product_recommendation app=support caller=generate_product_recommendation provider=groq-fallback model=qwen/qwen3.8-27b ...
AI_REQUEST_PROMPT request_id=5bef83265ea0 ... <user_request>\nList out all the wireless products from your database\n</user_request> ...
```

Filter Vercel Runtime Logs by `AI_USER_QUESTION`, `ai_commerce.ai_requests`, or a specific `request_id`.

### 2. Shared natural-language understanding across Support AI features

- Strengthened the shared Qwen/Ollama analyst system prompt to interpret intent and paraphrases rather than requiring exact keywords or example wording.
- Added shared prompt rules and a clearly delimited verbatim `<user_request>` block for Product Lookup, Product Recommendations, Order Lookup, Create Ticket, and free-form Support Copilot answers.
- Explicitly distinguishes request/source framing ("list out", "could you show me", "from your database", "in the system") from real constraints while preserving budget, stock, product type, compatibility, status, chronology, count, and negation.

### 3. Product Lookup & Recommendations: safe semantic fallback

- Data-source words such as `database`, `db`, `dataset`, and `record` no longer become mandatory catalog attributes; complete clauses such as "in the system", "from your database", and "on the website" are stripped as framing without globally removing meaningful product words.
- High-confidence lexical matches still use a compact catalog shortlist.
- When lexical matching is inconclusive, Qwen receives the live catalog for semantic matching (including implied use cases) instead of the backend returning an early false "no match".
- Deterministic price and stock constraints remain enforced before semantic matching.
- Negated requests such as "except wireless" or "not out of stock" bypass positive keyword shortcuts and are evaluated semantically.
- Qwen's valid empty result in semantic mode remains a true no-match response; it never triggers an unrelated full-catalog dump for "list all" wording.
- Exact product names are still validated against database rows, duplicates are removed, price ordering is preserved, and "only one"/"top N" limits are applied after AI selection.
- Prompts now include available brand, SKU, specifications, and target-audience fields so the model can verify the same facts used during retrieval.
- Analytical calls allow up to 1,400 output tokens initially; a Groq response with `finish_reason=length` is retried once with up to 2,400 tokens. `finish_reason` and `max_tokens` are logged, and still-truncated output is rejected rather than salvaged into a misleading partial product list.

### 4. Order Lookup: intent-safe selection and calculations

- Yes/no questions such as "Has the latest order been delivered?" verify the latest order instead of filtering it out and selecting an older delivered order.
- Explicit IDs, price bounds, recency, and count selection run before deterministic calculations, fixing scoped questions such as "items in the latest order", "orders under ₹500", and "average of my last two orders".
- Negation, date ranges, specific ordered products, and payment-scoped questions retain the full verified order history for Qwen instead of triggering an unscoped regex metric shortcut.
- Natural aggregate answers can return a concise factual answer with `orders: []` rather than forcing every order card onto the screen.
- Order prompts now include payment method/status and item unit prices where available.
- `purchase` is treated as a natural equivalent of singular `order` for latest/oldest selection.

### 5. Create Ticket & Support UI

- Create Ticket draft generation now receives the selected `customer_id` from the frontend and includes verified Customer 360 + five most recent order summaries in its dynamic prompt.
- The model may attach a verified order number only when the statement clearly refers to that order; it must not invent or attach unrelated facts.
- Legacy Support Copilot preserves original question casing/order codes and falls back to grounded natural-language answering instead of requiring a fixed command keyword.
- Replaced stale hardcoded Llama captions with model-neutral Groq Cloud AI descriptions.

## Verification

- Backend: **94 passed** (`JWT_SECRET_KEY=test-secret python -m pytest -q`).
- Added **31** focused tests covering the exact reported paraphrase, equivalent phrasings, implied use cases, semantic no-match behavior, truncated-JSON protection and output-budget retry, budget enforcement, negation, scoped order metrics, date/item order questions, Create Ticket context, Ticket Summary correlation, multiline log safety, and a simulated Vercel/Groq request/response cycle.
- Frontend: `npm --prefix frontend run lint` — **passed**.
- Production build: `npm run build` — **passed**.
- No database migration or new environment variable is required.
