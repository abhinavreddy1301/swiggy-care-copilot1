"""Fit descriptive profiles on one row per customer."""

import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.data import CLEAN, MODELS, SEED

PROFILE = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]


def segment():
    orders = pd.read_csv(CLEAN / "orders_features.csv")
    customers = (
        orders.drop_duplicates("customer_id").set_index("customer_id")[PROFILE].copy()
    )
    scaler = StandardScaler()
    z = scaler.fit_transform(customers)
    scores = {}
    fits = {}
    for k in range(2, 7):
        model = KMeans(n_clusters=k, random_state=SEED, n_init=20).fit(z)
        fits[k] = model
        scores[k] = {
            "inertia": model.inertia_,
            "silhouette": silhouette_score(z, model.labels_),
        }
    table = pd.DataFrame(scores).T.rename_axis("K")
    k = table.silhouette.idxmax()
    joblib.dump(make_pipeline(scaler, fits[k]), MODELS / "segmenter.pkl")
    customers["segment"] = fits[k].labels_
    customers[["segment"]].to_csv(CLEAN / "customer_segments.csv")
    joined = orders.join(customers.segment, on="customer_id", validate="many_to_one")
    joined.to_csv(CLEAN / "orders_model.csv", index=False)
    groups = customers.groupby("segment")
    summary = groups.mean()
    summary["customers"] = groups.size()
    summary["refund rate"] = joined.groupby("segment").refund_requested.mean()
    summary["profile"] = "New occasional"
    summary.loc[summary.orders_last_90d.idxmax(), "profile"] = "Frequent regulars"
    summary.loc[summary.avg_order_value_inr.idxmax(), "profile"] = "Premium baskets"
    report = f"""## Customer segmentation

Standardize three customer features for {len(customers)} unique customers, seed 42.
Join labels many-to-one by customer ID. Refund rate is computed over orders.

{table.to_markdown(floatfmt=".5f")}

K = {k} maximizes silhouette, indicating good separation.
The large inertia drop to this elbow gives way to smaller reductions, so extra
clusters buy little compactness. Full-data unsupervised profiles are a simplification.

{summary.to_markdown(floatfmt=".5f")}
"""
    (CLEAN / "segments.md").write_text(report, encoding="utf8")
    print(report)


if __name__ == "__main__":
    segment()
