import pytest

from src.text import classify_ticket, normalize


@pytest.mark.parametrize("bad", ["", "  ", None, 11, "x" * 5001, "!!!"])
def test_invalid(bad):
    with pytest.raises(ValueError):
        classify_ticket(bad)


def test_classify():
    assert normalize("Hi! #ORD000987 https://help.example") == "hi"
    assert (
        classify_ticket("One item is missing from my order.")["category"]
        == "wrong_or_missing_item"
    )
    assert classify_ticket("zzzzzzz")["category"] == "unknown"
    mixed = classify_ticket("my food was cold and the app keeps crashing")
    assert len(mixed["alternatives"]) == 2 and 0 < mixed["confidence"] < 1
