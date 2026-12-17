"""Thin tool adapters for the agent."""

from functools import cache

import pandas as pd

from src.data import CLEAN
from src.llm import mock_llm
from src.predict import predict_refund_risk
from src.rag import retrieve_policy
from src.text import classify_ticket


@cache
def orders():
    return pd.read_csv(CLEAN / "orders.csv").set_index(
        "order_id", verify_integrity=True
    )


def predict_refund_risk_tool(order_id):
    if order_id not in orders().index:
        raise LookupError("Unknown synthetic order ID")
    return predict_refund_risk(orders().loc[order_id].to_dict())


def classify_ticket_tool(text):
    return classify_ticket(text)


def retrieve_policy_tool(question):
    return retrieve_policy(question)


def answer_policy_question_tool(question, evidence):
    return mock_llm(question, evidence)
