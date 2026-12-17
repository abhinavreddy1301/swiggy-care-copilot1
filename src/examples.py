"""Generate a reproducible conversation report using disposable history."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from src import memory
from src.agent import chat
from src.data import DOC


def report():
    doc = """# Tool coordination

A deterministic Python router separates clauses and checks risk terms before
distinguishing questions from complaints. predict_refund_risk_tool looks up a
clean order and scores it. classify_ticket_tool ranks complaint labels.
retrieve_policy_tool finds evidence and answer_policy_question_tool quotes it.
No tool can change an order, check a real account or issue a refund.

SQLite records question, reply, categories, last order and citations per session.
An order ID carries forward for risk follow-ups and P02 supports a payment-method
follow-up. Use memory.history and memory.clear to read or remove a session.
Only basic email and long number redaction is applied. Use synthetic messages
and unique session IDs. No authentication, encryption or automatic expiry.
Clause splitting is heuristic and can separate related phrases. Single-order
queries only. Status questions can receive only general handbook guidance.

## Recorded session
"""
    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(memory, "DB", Path(directory) / "demo.sqlite3"),
    ):
        for question in [
            "Is order ORD000123 likely to get a refund?",
            "My food arrived 50 minutes late.",
            "My UPI payment was deducted but order was not confirmed.",
            "Where is my refund?",
            "How long does a card refund take?",
            "What about UPI?",
            "One item is missing from my order and my app keeps crashing.",
        ]:
            result = chat("demo", question)
            doc += (
                f"\n**Customer** {question}\n\n"
                + result["response"].replace("\n", "\n\n")
                + "\n"
            )
    (DOC / "agent_report.md").write_text(doc, encoding="utf8")


if __name__ == "__main__":
    report()
