from src.llm import INSUFFICIENT, build_prompt, mock_llm
from src.rag import index, retrieve_policy


def test_handbook():
    assert len(index()[0]) == 12
    for n, q in enumerate(
        [
            "My food arrived 50 minutes late.",
            "How long does a card refund take?",
            "One item is missing from my order.",
            "My food was stale.",
            "My UPI payment was deducted but order was not confirmed.",
            "Can I pay cash on delivery?",
            "Can I cancel my order?",
            "Can I combine promo codes?",
            "How do I change my mobile number?",
            "My app keeps crashing.",
            "What are Gold membership benefits?",
            "How is an unresolved ticket escalated?",
        ],
        1,
    ):
        hits = retrieve_policy(q)
        expected = f"P{n:02}"
        body = next(h["text"] for h in hits if h["policy_id"] == expected)
        answer = mock_llm(q, hits)
        assert answer == f"[{expected}] {body}" and answer in build_prompt(q, hits)


def test_no_evidence():
    q = "Can I book a flight?"
    assert mock_llm(q, retrieve_policy(q)) == mock_llm(q, []) == INSUFFICIENT
    assert (
        mock_llm("refund?", [{"policy_id": "P02", "score": 1, "text": "made up"}])
        == INSUFFICIENT
    )
