"""Shared single and file-based risk scoring."""

from functools import cache

import joblib
import pandas as pd

from src.data import CLEAN, MODELS
from src.features import build_features
from src.train import design

RISK_THRESHOLD = 0.2


@cache
def load_model(version="v2"):
    if version not in {"v1", "v2"}:
        raise ValueError("Use v1 or v2")
    return joblib.load(MODELS / f"model_{version}.pkl")


@cache
def assignments():
    return pd.read_csv(CLEAN / "customer_segments.csv", index_col="customer_id").segment


def score(frame):
    features = build_features(frame.drop(columns="refund_requested", errors="ignore"))
    features["segment"] = features.customer_id.map(assignments())
    if features.segment.isna().any():
        raise ValueError("Unknown customer ID")
    return load_model("v2").predict_proba(design(features))[:, 1]


def predict_one(order_dict):
    return float(score(pd.DataFrame([order_dict]))[0])


def predict_batch(input_csv, output_csv):
    frame = pd.read_csv(input_csv)
    p = score(frame)
    result = pd.DataFrame(
        {"order_id": frame.order_id, "probability": p, "flag": p >= RISK_THRESHOLD}
    )
    result.to_csv(output_csv, index=False)
    return p
