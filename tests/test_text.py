import pytest

from src.text import classify_ticket, clean_text, tfidf_manual


@pytest.mark.parametrize("bad", ["", "  ", None, 11, "x" * 5001, "!!!"])
def test_invalid(bad):
    with pytest.raises(ValueError):
        classify_ticket(bad)


def test_classify():
    assert clean_text("Hi! #ORD000987 https://help.example") == "hi"
    assert (
        classify_ticket("One item is missing from my order.")[0]
        == "wrong_or_missing_item"
    )
    category, confidence = classify_ticket(
        "my food was cold and the app keeps crashing"
    )
    assert category and 0 < confidence <= 1


def test_corpus():
    import math

    from src.data import read_tickets

    assert read_tickets().ticket_text.map(clean_text).str.fullmatch("[a-z ]+").all()
    assert tfidf_manual(["one two two", "one"], 0, "two") == pytest.approx(
        2 / 3 * math.log(2)
    )
