import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import app
from src.data import CLEAN


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_api(client):
    assert client.get("/health").json()["model_version"] == "v2"
    assert "/ask" in client.get("/").json()["endpoints"]
    assert "Swagger UI" in client.get("/docs").text
    for asset in ("swagger-ui-bundle.js", "swagger-ui.css"):
        assert client.get("/static-offline-docs/" + asset).status_code == 200
    assert {"/predict-risk", "/ask", "/health", "/triage"} <= client.get(
        "/openapi.json"
    ).json()["paths"].keys()
    order = (
        pd.read_csv(CLEAN / "orders_clean.csv", nrows=1)
        .drop(columns="refund_requested")
        .iloc[0]
        .to_dict()
    )
    risk = client.post("/predict-risk", json=order).json()
    assert risk["flag"] == (risk["probability"] >= risk["threshold"])
    for bad in [{}, dict(order, promised_eta_min=0), dict(order, customer_id="C9999")]:
        assert client.post("/predict-risk", json=bad).status_code == 422
    assert (
        client.post("/triage", json={"ticket_text": "My app keeps crashing."}).json()[
            "category"
        ]
        == "app_or_account"
    )
    for text in ["", "   ", "x" * 5001]:
        assert client.post("/triage", json={"ticket_text": text}).status_code == 422


def test_sessions(client):
    def ask(session, msg):
        return client.post("/ask", json={"session_id": session, "message": msg})

    assert ask("a", "   ").status_code == 422
    assert ask("a", "ORD00026").status_code == 422
    assert ask("a", "ORD999999").status_code == 404
    assert ask("a", "ORD000266 was late").status_code == 200
    assert "104 minutes" in ask("a", "Any compensation?").json()["answer"]
    assert "ORD000266" not in ask("b", "Which order was it?").json()["answer"]
