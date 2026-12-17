"""Read-only tools for synthetic order support."""

import re
from functools import cache

import pandas as pd

from src.data import CLEAN
from src.predict import RISK_THRESHOLD, predict_one
from src.rag import retrieve


@cache
def orders():
    return pd.read_csv(CLEAN / "orders_clean.csv").set_index(
        "order_id", drop=False, verify_integrity=True
    )


def lookup(order_id):
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD[0-9]{6}", order_id):
        return {"error": "Malformed order ID"}
    if order_id not in orders().index:
        return {"error": "Order not found"}
    return orders().loc[order_id].to_dict()


def get_order_details(order_id):
    """Return delivery context and the signed delay without the training label."""
    row = lookup(order_id)
    if "error" in row:
        return row
    fields = [
        "order_id",
        "city",
        "payment_mode",
        "promised_eta_min",
        "actual_delivery_min",
        "order_value_inr",
        "membership_level",
    ]
    return {
        **{k: row[k] for k in fields},
        "delay_min": row["actual_delivery_min"] - row["promised_eta_min"],
    }


def compensation(delay):
    """P01 has inclusive lower bounds and non-stacking credits."""
    return 100 if delay >= 60 else 50 if delay >= 30 else 0


def check_delay_compensation(order_id):
    """Compute P01 wallet credit in INR from recorded delivery times."""
    row = lookup(order_id)
    if "error" in row:
        return row
    delay = row["actual_delivery_min"] - row["promised_eta_min"]
    return {"delay_min": delay, "amount_inr": compensation(delay), "policy_id": "P01"}


def predict_refund_risk(order_id):
    """Estimate request probability from cleaned features and model v2."""
    row = lookup(order_id)
    if "error" in row:
        return row
    p = predict_one(row)
    return {"probability": p, "threshold": RISK_THRESHOLD, "flag": p >= RISK_THRESHOLD}


def search_policy(query):
    """Return three policy sections ranked by cosine similarity."""
    return {"results": retrieve(query, k=3)}
