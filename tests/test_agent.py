from src.agent import run_agent
from src.memory import Memory
from src.examples import script, scenarios, actions


def test_context():
    session = Memory()
    results = [run_agent(q, session) for q in script("dialogue.txt")]
    assert all(row["buffer_tokens"] <= 150 for row in results)
    assert "104 minutes" in results[2]["answer"] and "INR 100" in results[2]["answer"]
    assert (
        results[10]["dropped"]
        and "Aarav" in results[10]["answer"]
        and "ORD000266" in results[10]["answer"]
    )
    assert results[11]["recalled"][0]["turn"] == 6
    assert (
        "Turn 6" in results[11]["answer"] and "mobile number" in results[11]["answer"]
    )
    assert len(session.vector_memory) == 12


def test_combined():
    r = run_agent("Is ORD000266 likely to get a refund?", Memory())
    assert actions(r) == [
        "get_order_details",
        "check_delay_compensation",
        "predict_refund_risk",
    ]
    assert all(
        set(t) == {"thought", "action", "action_input", "observation"}
        for t in r["trace"]
    )
    assert scenarios().matches.all()


def test_bad_id():
    for message in (" ", "Where is ORD00026?"):
        assert run_agent(message, Memory())["trace"] == []
    assert actions(run_agent("Where is ORD999999?", Memory())) == ["get_order_details"]
