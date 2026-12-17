from src.memory import Memory


def test_buffer():
    a, b = Memory(), Memory()
    a.update_facts("I am Aarav from Pune", "ORD000266")
    a.remember("Change my registered number", "ok")
    a.remember("New topic", "word " * 149)
    assert len(a.buffer) == 4 and len(a.history_for_prompt()) == 1
    assert a.key_facts == {"city": "Pune", "name": "Aarav", "order_id": "ORD000266"}
    assert a.recall("Change my registered number")[0]["turn"] == 1
    assert b.recall("Change my registered number") == [] and not b.key_facts
