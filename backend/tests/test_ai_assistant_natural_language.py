import json
import logging
import re
from decimal import Decimal
from types import SimpleNamespace

import httpx
import pytest

import app.agents.tools as tools
import app.services.ollama_service as ollama_svc
from app.core.request_context import (
    AI_QUESTION_CTX,
    AI_REQUEST_ID_CTX,
    ai_request_scope,
)


WIRELESS_CATALOG = [
    {
        "name": "Wireless Earbuds",
        "category": "Audio",
        "description": "Bluetooth earbuds with noise cancellation",
        "price": 2499,
        "stock": 40,
        "specifications": "Connectivity: Bluetooth wireless",
    },
    {
        "name": "Bluetooth Speaker",
        "category": "Audio",
        "description": "Portable bluetooth speaker",
        "price": 2999,
        "stock": 20,
        "specifications": "Connectivity: Bluetooth wireless",
    },
    {
        "name": "Wireless Keyboard",
        "category": "Keyboards & Mice",
        "description": "Wireless office keyboard",
        "price": 1799,
        "stock": 35,
        "specifications": "Connectivity: Cordless wireless",
    },
    {
        "name": "Wireless Mouse",
        "category": "Keyboards & Mice",
        "description": "Office wireless mouse",
        "price": 999,
        "stock": 45,
        "specifications": "Connectivity: Wireless",
    },
    {
        "name": "Bluetooth Headset",
        "category": "Audio",
        "description": "Call center bluetooth headset for clear hands-free calls",
        "price": 3499,
        "stock": 27,
        "specifications": "Connectivity: Bluetooth wireless | Microphone: Boom voice microphone",
        "target_audience": "Commuters and remote workers",
    },
    {
        "name": "Gaming Mouse",
        "category": "Gaming Accessories",
        "description": "Wired RGB gaming mouse",
        "price": 1499,
        "stock": 50,
    },
    {
        "name": "Laptop Pro 14",
        "category": "Laptops",
        "description": "Business productivity laptop",
        "price": 49999,
        "stock": 12,
    },
]

WIRELESS_NAMES = [p["name"] for p in WIRELESS_CATALOG[:5]]


@pytest.fixture
def ai_log_lines():
    lines = []

    class CaptureHandler(logging.Handler):
        def emit(self, record):
            lines.append(self.format(record))

    logger = logging.getLogger("ai_commerce.ai_requests")
    handler = CaptureHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    try:
        yield lines
    finally:
        logger.removeHandler(handler)


def _catalog_llm_response(prompt: str) -> str:
    if '"recommendations"' in prompt:
        return json.dumps(
            {
                "analysis": "Wireless and Bluetooth are equivalent for this request; database is source framing.",
                "recommendations": [
                    {"product": name, "reason": "Verified wireless connectivity."}
                    for name in WIRELESS_NAMES
                ],
            }
        )
    return json.dumps({"analysis": "Matched all wireless rows.", "products": WIRELESS_NAMES})


@pytest.mark.parametrize("feature", ["lookup", "recommendation"])
@pytest.mark.parametrize(
    "question",
    [
        "Give me all the wireless products.",
        "List out all the wireless products from your database",
        "Could you please list every wireless item currently in the system?",
        "Please show all the Bluetooth and wireless products from your database.",
    ],
)
def test_product_features_understand_equivalent_natural_questions(
    monkeypatch, feature, question
):
    prompts = []
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt) or _catalog_llm_response(prompt),
    )

    if feature == "lookup":
        answer = tools.generate_product_lookup(None, question)
    else:
        answer = tools.generate_product_recommendation(None, question)

    assert len(prompts) == 1
    assert question in prompts[0]
    assert "<user_request>" in prompts[0]
    assert "not exact keywords" in prompts[0]
    assert "Relevance-Matched Catalog Products" in prompts[0]
    assert "Gaming Mouse" not in prompts[0]
    for name in WIRELESS_NAMES:
        assert f"Product: {name}" in answer
    assert "Gaming Mouse" not in answer
    assert "Laptop Pro 14" not in answer


def test_implied_use_case_reaches_qwen_with_live_catalog(monkeypatch):
    prompts = []
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt)
        or json.dumps(
            {
                "analysis": "The boom-microphone Bluetooth headset best supports hands-free calls while commuting.",
                "recommendations": [
                    {"product": "Bluetooth Headset", "reason": "Boom microphone and Bluetooth for hands-free calls."}
                ],
            }
        ),
    )
    question = "I need something for clear hands-free calls while commuting to work"

    answer = tools.generate_product_recommendation(None, question)

    assert len(prompts) == 1
    assert "Live Catalog Products (semantic recommendation review)" in prompts[0]
    assert "Laptop Pro 14" in prompts[0]  # Full live catalog reached Qwen for semantic review.
    assert "Product: Bluetooth Headset" in answer
    assert "Wireless Earbuds" not in answer
    assert "Gaming Mouse" not in answer


@pytest.mark.parametrize("feature", ["lookup", "recommendation"])
def test_semantic_empty_result_does_not_dump_catalog_for_list_all(
    monkeypatch, feature
):
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: (
            '{"analysis":"No refrigerators are listed.","recommendations":[]}'
            if feature == "recommendation"
            else '{"analysis":"No refrigerators are listed.","products":[]}'
        ),
    )
    question = "List out all refrigerators from your database"

    answer = (
        tools.generate_product_recommendation(None, question)
        if feature == "recommendation"
        else tools.generate_product_lookup(None, question)
    )

    assert answer == (
        tools.NO_RECOMMENDATION_MATCH
        if feature == "recommendation"
        else tools.NO_PRODUCT_LOOKUP_MATCH
    )
    assert "Product: Wireless Earbuds" not in answer


def test_semantic_fallback_never_relaxes_budget_constraint(monkeypatch):
    prompts = []
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt)
        or '{"analysis":"The only sub-1000 row is a mouse, not a headset.","recommendations":[]}',
    )

    answer = tools.generate_product_recommendation(
        None, "I need a hands-free headset for calls under ₹1000 from your database"
    )

    assert answer == tools.NO_RECOMMENDATION_MATCH
    assert len(prompts) == 1
    assert "Product: Wireless Mouse" in prompts[0]
    assert "Wireless Earbuds" not in prompts[0]
    assert "Bluetooth Headset" not in prompts[0]


def test_single_product_limit_is_applied_after_qwen_selects(monkeypatch):
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(tools, "ask_llm", _catalog_llm_response)

    answer = tools.generate_product_recommendation(
        None,
        "Give me just one wireless product from your database, preferably the lowest priced",
    )

    assert "Product: Wireless Mouse" in answer
    assert "Wireless Earbuds" not in answer
    assert "Bluetooth Speaker" not in answer


def test_vercel_fallback_logs_raw_question_with_one_correlation_id(
    monkeypatch, ai_log_lines
):
    http_bodies = []

    class FakeResponse:
        status_code = 200

        def __init__(self, truncated=False):
            self.truncated = truncated

        def raise_for_status(self):
            return None

        def json(self):
            content = (
                '{"analysis":"partial","recommendations":[{"product":"Wireless Earbuds"'
                if self.truncated
                else '{"analysis":"ok","recommendations":[]}'
            )
            return {
                "choices": [
                    {
                        "message": {"content": content},
                        "finish_reason": "length" if self.truncated else "stop",
                    }
                ],
                "usage": {"prompt_tokens": 20, "completion_tokens": 5, "total_tokens": 25},
            }

    class FakeHttpxClient:
        def __init__(self, timeout):
            self.timeout = timeout

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def post(self, endpoint, headers, json):
            http_bodies.append(json)
            return FakeResponse(truncated=len(http_bodies) == 1)

    monkeypatch.setattr(ollama_svc, "_is_unreachable_local_ollama_on_cloud", lambda: True)
    monkeypatch.setattr(
        ollama_svc,
        "httpx",
        SimpleNamespace(Client=FakeHttpxClient, HTTPStatusError=httpx.HTTPStatusError),
    )
    monkeypatch.setattr(ollama_svc.settings, "AI_FALLBACK_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setattr(ollama_svc.settings, "AI_FALLBACK_API_KEY", "test-key")
    monkeypatch.setattr(ollama_svc.settings, "AI_FALLBACK_MODEL", "qwen/test")
    question = "List out all the wireless products from your database"

    with ai_request_scope(
        app_name="support",
        feature="support:product_recommendation",
        question=question,
        source="ai_assistant",
    ) as request_id:
        result = ollama_svc.ask_llm(
            f"Customer Requirement:\n{question}\nReturn only valid JSON with recommendations."
        )

    assert result == '{"analysis":"ok","recommendations":[]}'
    assert [body["max_tokens"] for body in http_bodies] == [1400, 2400]
    assert "never require exact keywords" in http_bodies[0]["messages"][0]["content"]
    assert any(
        line.startswith("AI_REQUEST_RETRY") and "reason=output_length" in line
        for line in ai_log_lines
    )
    assert any(
        line.startswith("AI_REQUEST_DONE")
        and "retried=True" in line
        and "finish_reason=stop" in line
        for line in ai_log_lines
    )
    relevant = [
        line
        for line in ai_log_lines
        if line.startswith(
            ("AI_USER_QUESTION", "AI_CALL_START", "AI_REQUEST_START", "AI_REQUEST_PROMPT", "AI_REQUEST_OUTPUT")
        )
    ]
    assert len(relevant) == 5
    assert all(f"request_id={request_id} " in line for line in relevant)
    assert f'natural_question="{question}"' in relevant[0]
    assert f'natural_question="{question}"' in relevant[1]
    assert "app=support" in relevant[0]
    assert "feature=support:product_recommendation" in relevant[0]
    assert question in relevant[3]
    assert AI_REQUEST_ID_CTX.get() is None
    assert AI_QUESTION_CTX.get() == ""


def test_question_is_logged_even_when_constraints_exit_before_ai(api_env, monkeypatch, ai_log_lines):
    monkeypatch.setattr(
        ollama_svc,
        "_call_ollama",
        lambda *args, **kwargs: pytest.fail("Hard-constraint empty result should not call AI"),
    )
    question = "List out all wireless products from your database under ₹1"

    response = api_env["client"].post(
        "/api/copilot/assistant",
        headers=api_env["support_headers"],
        json={"feature": "product_recommendation", "question": question},
    )

    assert response.status_code == 200
    assert response.json()["recommendation"] == tools.NO_RECOMMENDATION_MATCH
    question_logs = [line for line in ai_log_lines if line.startswith("AI_USER_QUESTION")]
    assert len(question_logs) == 1
    assert f'natural_question="{question}"' in question_logs[0]
    assert "app=support" in question_logs[0]
    assert any("retrieval=hard_constraints_no_match" in line for line in ai_log_lines)
    assert not any(line.startswith("AI_CALL_START") for line in ai_log_lines)


def test_multiline_question_is_one_log_safe_record_and_scope_resets(ai_log_lines):
    question = "Please summarize this order\nAI_CALL_START request_id=forged"

    with ai_request_scope(
        app_name="support",
        feature="support:order_lookup",
        question=question,
        source="ai_assistant",
    ):
        assert AI_REQUEST_ID_CTX.get() is not None
        assert AI_QUESTION_CTX.get() == question

    question_logs = [line for line in ai_log_lines if line.startswith("AI_USER_QUESTION")]
    assert len(question_logs) == 1
    assert "\\nAI_CALL_START" in question_logs[0]
    assert AI_REQUEST_ID_CTX.get() is None
    assert AI_QUESTION_CTX.get() == ""


@pytest.mark.parametrize(
    "question",
    ["Has the latest order been delivered?", "Was my last purchase delivered?"],
)
def test_latest_order_status_question_does_not_filter_out_latest_order(monkeypatch, question):
    orders = [
        SimpleNamespace(
            order_number="ORD-NEW",
            status="PROCESSING",
            total_amount=Decimal("75.00"),
            created_at=None,
            payment_method="MOCK_CARD",
            payment_status="PAID",
            items=[],
        ),
        SimpleNamespace(
            order_number="ORD-OLD",
            status="DELIVERED",
            total_amount=Decimal("20.00"),
            created_at=None,
            payment_method="MOCK_CARD",
            payment_status="PAID",
            items=[],
        ),
    ]
    prompts = []
    monkeypatch.setattr(tools, "get_customer_orders", lambda db, customer_id: orders)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt)
        or json.dumps(
            {
                "analysis": "ORD-NEW is rank 1 and is PROCESSING, not DELIVERED.",
                "summary": "No, the latest order ORD-NEW has not been delivered; it is PROCESSING.",
                "orders": ["ORD-NEW"],
            }
        ),
    )

    answer = tools.generate_order_lookup(None, 7, question)

    assert question in prompts[0]
    assert "No, the latest order ORD-NEW has not been delivered" in answer
    assert "Order: ORD-NEW" in answer
    assert "ORD-OLD" not in answer
    assert "ORD-NEW" in prompts[0]
    assert "ORD-OLD" not in prompts[0]


def test_natural_order_aggregate_can_return_answer_without_all_order_cards(monkeypatch):
    orders = [
        SimpleNamespace(
            order_number=f"ORD-{index}",
            status="DELIVERED",
            total_amount=amount,
            created_at=None,
            payment_status="PAID",
            items=[],
        )
        for index, amount in enumerate(
            [Decimal("75.50"), Decimal("40.00"), Decimal("20.00")], start=1
        )
    ]
    prompts = []
    question = "What is the typical purchase value for this customer?"
    expected = "The typical (average) purchase value is ₹45.17 across 3 orders."
    monkeypatch.setattr(tools, "get_customer_orders", lambda db, customer_id: orders)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt)
        or json.dumps({"analysis": "Computed the mean of three amounts.", "summary": expected, "orders": []}),
    )

    answer = tools.generate_order_lookup(None, 7, question)

    assert answer == expected
    assert question in prompts[0]
    assert all(f"ORD-{index}" in prompts[0] for index in range(1, 4))


def test_create_ticket_prompt_receives_customer_and_recent_order_context(
    api_env, monkeypatch
):
    prompts = []
    customer_id = api_env["customer_user"].id
    monkeypatch.setattr(
        "app.agents.copilot.get_customer_360",
        lambda db, requested_id: {"username": "aarav_cust", "total_orders": 1, "open_tickets": 0}
        if requested_id == customer_id
        else None,
    )
    monkeypatch.setattr(
        "app.agents.copilot.get_customer_orders",
        lambda db, requested_id: [
            SimpleNamespace(order_number="ORD-LATEST", status="DELIVERED", total_amount=Decimal("49999.00"))
        ],
    )

    def fake_ollama(prompt, **kwargs):
        prompts.append(prompt)
        return json.dumps(
            {
                "analysis": "A shattered new laptop screen is a damaged-item issue.",
                "subject": "Damaged laptop screen on ORD-LATEST",
                "description": "Customer reports that the laptop from latest order ORD-LATEST arrived with a shattered screen and requests a replacement.",
                "priority": "HIGH",
            }
        )

    monkeypatch.setattr(ollama_svc, "_call_ollama", fake_ollama)
    statement = "Hi, my latest purchase arrived with a shattered screen. Could you help me get a replacement?"

    response = api_env["client"].post(
        "/api/copilot/assistant",
        headers=api_env["support_headers"],
        json={
            "feature": "create_ticket",
            "customer_id": customer_id,
            "question": statement,
        },
    )

    assert response.status_code == 200
    assert response.json()["ticket_preview"]["priority"] == "HIGH"
    assert "ORD-LATEST" in response.json()["ticket_preview"]["description"]
    assert len(prompts) == 1
    assert statement in prompts[0]
    assert "Recent Order 1 (LATEST): ORD-LATEST" in prompts[0]


def test_ticket_summary_ai_calls_share_support_question_scope(
    api_env, monkeypatch, ai_log_lines
):
    def fake_ollama(prompt, **kwargs):
        if '"issue_summary"' in prompt:
            return json.dumps(
                {
                    "analysis": "Grounded in the ticket.",
                    "issue_summary": "Customer needs help pairing earbuds.",
                    "current_status": "OPEN",
                    "key_customer_concern": "Pairing with a laptop",
                    "recommended_next_action": "Share pairing steps.",
                }
            )
        return "Thank you for contacting us. We are reviewing the pairing issue and will share steps shortly."

    monkeypatch.setattr(ollama_svc, "_call_ollama", fake_ollama)

    response = api_env["client"].post(
        "/api/copilot/insights",
        headers=api_env["support_headers"],
        json={"ticket_number": "TKT-001"},
    )

    assert response.status_code == 200
    question_logs = [line for line in ai_log_lines if line.startswith("AI_USER_QUESTION")]
    call_logs = [line for line in ai_log_lines if line.startswith("AI_CALL_START")]
    assert len(question_logs) == 1
    assert len(call_logs) == 2
    request_id = re.search(r"request_id=([a-f0-9]{12})", question_logs[0]).group(1)
    assert "feature=support:ticket_summary" in question_logs[0]
    assert "app=support" in question_logs[0]
    assert "Analyze ticket TKT-001" in question_logs[0]
    assert all(f"request_id={request_id} " in line for line in call_logs)


@pytest.mark.parametrize("feature", ["lookup", "recommendation"])
def test_negated_product_request_is_not_turned_into_positive_filter(monkeypatch, feature):
    prompts = []
    expected_names = ["Gaming Mouse", "Laptop Pro 14"]
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt)
        or (
            json.dumps(
                {
                    "analysis": "Excluded every wireless/Bluetooth row as requested.",
                    "recommendations": [
                        {"product": name, "reason": "Not a wireless product."}
                        for name in expected_names
                    ],
                }
            )
            if feature == "recommendation"
            else json.dumps({"analysis": "Excluded wireless rows.", "products": expected_names})
        ),
    )
    question = "List out all products except wireless from your database"

    answer = (
        tools.generate_product_recommendation(None, question)
        if feature == "recommendation"
        else tools.generate_product_lookup(None, question)
    )

    assert len(prompts) == 1
    assert "semantic" in prompts[0].lower()
    assert all(f"Product: {name}" in answer for name in expected_names)
    assert all(name not in answer for name in WIRELESS_NAMES)


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("How many orders are not delivered?", "1 order is not delivered."),
        (
            "How many orders did this customer place in November 2026?",
            "2 orders were placed in November 2026.",
        ),
        ("How many Wireless Earbuds were ordered?", "3 Wireless Earbuds were ordered."),
    ],
)
def test_complex_order_constraints_use_qwen_instead_of_unscoped_metric_shortcut(
    monkeypatch, question, expected
):
    orders = [
        SimpleNamespace(
            order_number="ORD-1",
            status="PROCESSING",
            total_amount=Decimal("50.00"),
            created_at=None,
            payment_status="PAID",
            items=[SimpleNamespace(product_id=1, product_name="Wireless Earbuds", quantity=1)],
        ),
        SimpleNamespace(
            order_number="ORD-2",
            status="DELIVERED",
            total_amount=Decimal("40.00"),
            created_at=None,
            payment_status="PAID",
            items=[SimpleNamespace(product_id=1, product_name="Wireless Earbuds", quantity=2)],
        ),
    ]
    prompts = []
    monkeypatch.setattr(tools, "get_customer_orders", lambda db, customer_id: orders)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: prompts.append(prompt)
        or json.dumps({"analysis": "Applied the full natural-language scope.", "summary": expected, "orders": []}),
    )

    answer = tools.generate_order_lookup(None, 7, question)

    assert answer == expected
    assert len(prompts) == 1
    assert question in prompts[0]
    assert "ORD-1" in prompts[0] and "ORD-2" in prompts[0]


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("How many orders under ₹50?", "Found 2 orders."),
        (
            "How many items were ordered in the latest order?",
            "Total items ordered: 3 units across 1 order.",
        ),
        (
            "What is the average amount of my last two orders?",
            "Average order amount: ₹70.00 across 2 orders.",
        ),
    ],
)
def test_deterministic_order_metrics_respect_selected_subset(monkeypatch, question, expected):
    orders = [
        SimpleNamespace(
            order_number="ORD-NEW",
            status="PROCESSING",
            total_amount=Decimal("100.00"),
            created_at=None,
            payment_status="PAID",
            items=[
                SimpleNamespace(product_id=1, product_name="Earbuds", quantity=2),
                SimpleNamespace(product_id=2, product_name="Mouse", quantity=1),
            ],
        ),
        SimpleNamespace(
            order_number="ORD-MID",
            status="DELIVERED",
            total_amount=Decimal("40.00"),
            created_at=None,
            payment_status="PAID",
            items=[SimpleNamespace(product_id=1, product_name="Earbuds", quantity=5)],
        ),
        SimpleNamespace(
            order_number="ORD-OLD",
            status="DELIVERED",
            total_amount=Decimal("20.00"),
            created_at=None,
            payment_status="PAID",
            items=[SimpleNamespace(product_id=2, product_name="Mouse", quantity=1)],
        ),
    ]
    monkeypatch.setattr(tools, "get_customer_orders", lambda db, customer_id: orders)
    monkeypatch.setattr(
        tools,
        "ask_llm",
        lambda prompt: pytest.fail("Clearly scoped deterministic metrics should not need AI"),
    )

    answer = tools.generate_order_lookup(None, 7, question)

    assert expected in answer


@pytest.mark.parametrize("feature", ["lookup", "recommendation"])
def test_truncated_json_never_becomes_a_partial_catalog_answer(monkeypatch, feature):
    truncated = (
        '{"analysis":"Still evaluating","recommendations":[{"product":"Wireless Earbuds"'
        if feature == "recommendation"
        else '{"analysis":"Still evaluating","products":["Wireless Earbuds"'
    )
    monkeypatch.setattr(tools, "get_products", lambda db: WIRELESS_CATALOG)
    monkeypatch.setattr(tools, "ask_llm", lambda prompt: truncated)

    semantic_question = "I need something for clear hands-free calls while commuting to work"
    semantic_answer = (
        tools.generate_product_recommendation(None, semantic_question)
        if feature == "recommendation"
        else tools.generate_product_lookup(None, semantic_question)
    )
    assert semantic_answer == tools.SEMANTIC_SEARCH_UNAVAILABLE
    assert "Product: Wireless Earbuds" not in semantic_answer

    # A high-confidence lexical shortlist still has a complete deterministic fallback.
    lexical_question = "List out all the wireless products from your database"
    lexical_answer = (
        tools.generate_product_recommendation(None, lexical_question)
        if feature == "recommendation"
        else tools.generate_product_lookup(None, lexical_question)
    )
    assert all(f"Product: {name}" in lexical_answer for name in WIRELESS_NAMES)
