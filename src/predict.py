"""Score one order mapping or a list of them."""

from functools import cache

import joblib
import pandas as pd

from src.data import MODELS
from src.features import engineer


@cache
def refund_model():
    return joblib.load(MODELS / "refund.joblib")


def predict_refund_risk(order_data, *, medium=None, high=None):
    single = isinstance(order_data, dict)
    frame = pd.DataFrame([order_data] if single else order_data)
    if frame.empty:
        raise ValueError("Supply at least one order")
    pipe, default = refund_model()
    high = default if high is None else high
    medium = high / 2 if medium is None else medium
    if not 0 < medium < high <= 1:
        raise ValueError("Expected 0 < medium < high <= 1")
    try:
        x = engineer(frame)
    except (KeyError, TypeError) as exc:
        raise ValueError("Invalid order features") from exc
    probabilities = pipe.predict_proba(x)[:, 1]
    factors = [{} for _ in probabilities]
    if hasattr(pipe[-1], "coef_"):
        # Signed contributions to log odds relative to the fitted intercept.
        contributions = pipe[0].transform(x) * pipe[-1].coef_[0]
        names = pipe[0].get_feature_names_out()
        for i, row in enumerate(contributions):
            factors[i] = {
                names[j].split("__", 1)[1]: round(float(row[j]), 4)
                for j in abs(row).argsort()[::-1][:4]
            }
    results = [
        {
            "probability": round(float(p), 10),
            "risk": "High" if p >= high else "Medium" if p >= medium else "Low",
            "prediction": int(p >= high),
            "log_odds_factors": f,
        }
        for p, f in zip(probabilities, factors)
    ]
    return results[0] if single else results
