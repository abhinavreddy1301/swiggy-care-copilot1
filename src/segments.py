"""Describe training customers without overweighting frequent purchasers."""

import joblib
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.data import MODELS, SEED

PROFILE = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]


def segment(orders):
    profiles = orders.drop_duplicates("customer_id")[PROFILE].copy()
    pipeline = make_pipeline(
        StandardScaler(), KMeans(n_clusters=3, n_init=20, random_state=SEED)
    )
    profiles["segment"] = pipeline.fit_predict(profiles)
    joblib.dump(pipeline, MODELS / "segments.joblib")
    return (
        profiles.groupby("segment")
        .mean()
        .join(profiles.segment.value_counts().rename("customers"))
    )
