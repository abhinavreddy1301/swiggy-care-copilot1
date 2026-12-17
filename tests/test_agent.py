import pytest

from src import memory
from src.agent import chat


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "DB", tmp_path / "test.sqlite3")


def test_context():
    assert memory.history("new") == []
    assert chat("a", "How long does a card refund take?")["citations"] == ["P02"]
    assert chat("a", "What about UPI?")["citations"] == ["P02"]
    assert len(memory.history("a")) == 2 and not memory.history("b")
    chat("b", "My app keeps crashing.")
    memory.clear("a")
    assert memory.history("a") == [] and memory.history("b")[0]["categories"] == [
        "app_or_account"
    ]


def test_combined():
    x = chat(
        "a",
        "Is order ORD000123 likely to get a refund? My food arrived 50 minutes late and one item is missing from my order.",
    )
    assert set(x["detected_intent"]) == {"refund_risk", "ticket", "policy"}
    assert x["citations"] == ["P01", "P03"]
    assert chat("a", "Predict risk again")["tool_results"][0]["order_id"] == "ORD000123"


def test_bad_id():
    with pytest.raises(LookupError):
        chat("a", "refund risk ORD999999")
    with pytest.raises(ValueError):
        chat("a", "refund risk ORD13")
