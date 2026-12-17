import json

from fastapi.testclient import TestClient

from app import app
from src import memory
from src.data import DOC

ORDER = {
    "actual_delivery_min": 75,
    "promised_eta_min": 30,
    "order_hour": 20,
    "weather": "Rain",
    "membership_level": "Gold",
    "payment_mode": "UPI",
    "city_tier": "Metro",
    "orders_last_90d": 14,
    "customer_tenure_days": 450,
    "order_value_inr": 400,
    "avg_order_value_inr": 325,
    "delivery_distance_km": 3.2,
    "restaurant_rating": 4.2,
    "items_count": 3,
}
CASES = [
    ("/", None, 200, "Lists chat", lambda x: "/chat" in x["endpoints"]),
    (
        "/health",
        None,
        200,
        "All models loaded",
        lambda x: x["policies"] == 12 and x["orders"] == 4000 and all(x.values()),
    ),
    (
        "/predict-refund",
        ORDER,
        200,
        "Valid probability",
        lambda x: 0 <= x["probability"] <= 1,
    ),
    (
        "/classify-ticket",
        {"ticket_text": "My app keeps crashing."},
        200,
        "App category",
        lambda x: x["category"] == "app_or_account",
    ),
    (
        "/retrieve-policy",
        {"question": "How long does a card refund take?", "k": 1},
        200,
        "Refund timeline",
        lambda x: x[0]["policy_id"] == "P02",
    ),
    (
        "/chat",
        {"session_id": "demo", "message": "One item is missing from my order."},
        200,
        "Missing item citation",
        lambda x: x["citations"] == ["P03"],
    ),
    (
        "/chat",
        {"session_id": "demo", "message": "Risk of ORD999999?"},
        404,
        "Unknown order",
        lambda x: "Unknown" in x["detail"],
    ),
    (
        "/classify-ticket",
        {"ticket_text": " "},
        422,
        "Empty input rejected",
        lambda x: bool(x["detail"]),
    ),
]


def exercise(client):
    log = "# API checks\n\nLocal FastAPI TestClient, isolated SQLite history.\n"
    for path, body, status, expected, check in CASES:
        method = "GET" if body is None else "POST"
        response = client.request(method, path, json=body)
        result = response.json()
        assert response.status_code == status and check(result), response.text
        log += f"\n## {method} {path}\n\nExpected {status} — {expected}. Actual {response.status_code}, passed.\n"
        for name, data in [("Request", body), ("Response", result)]:
            log += f"\n{name}\n\n```json\n{json.dumps(data, indent=2)}\n```\n"
    return log


def test_api(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "DB", tmp_path / "test.sqlite3")
    with TestClient(app) as client:
        exercise(client)
        assert "Swagger UI" in client.get("/docs").text
        for asset in ("swagger-ui-bundle.js", "swagger-ui.css"):
            assert client.get("/static-offline-docs/" + asset).status_code == 200
        assert len(client.get("/openapi.json").json()["paths"]) == 6
        for path, body in [
            ("/predict-refund", {}),
            ("/predict-refund", dict(ORDER, promised_eta_min=0)),
            ("/retrieve-policy", {"question": ""}),
            ("/chat", {"session_id": "a", "message": "risk ORD12"}),
            ("/classify-ticket", {"ticket_text": "x" * 5001}),
        ]:
            assert client.post(path, json=body).status_code == 422
        for q in ["How long does a card refund take?", "What about UPI?"]:
            assert client.post("/chat", json={"session_id": "b", "message": q}).json()[
                "citations"
            ] == ["P02"]


if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as directory, TestClient(app) as client:
        memory.DB = type(DOC)(directory) / "test.sqlite3"
        (DOC / "api_log.md").write_text(exercise(client), encoding="utf8")
