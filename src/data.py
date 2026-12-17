"""Validate raw inputs, export clean copies and generate descriptive reports."""

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
CLEAN = ROOT / "data/processed"
DOC = ROOT / "docs"
MODELS = ROOT / "models"
SEED = 42
LABELS = [
    "late_delivery",
    "wrong_or_missing_item",
    "payment_failure",
    "refund_status",
    "food_quality",
    "app_or_account",
]


def clean_orders(raw):
    x = raw.drop_duplicates().copy()
    x["order_date"] = pd.to_datetime(x.order_date, format="%d-%m-%Y", errors="raise")
    if (
        x.order_id.duplicated().any()
        or not x.order_id.str.fullmatch(r"ORD\d{6}", na=False).all()
    ):
        raise ValueError("Invalid or conflicting order IDs")
    for col in [
        "weather",
        "membership_level",
        "city",
        "city_tier",
        "cuisine_category",
        "payment_mode",
    ]:
        x[col] = x[col].str.strip().replace("", pd.NA).fillna("Unknown")
    for col, default in {"restaurant_rating": 4.1, "customer_age": 42}.items():
        x[col] = pd.to_numeric(x[col]).fillna(default)
    bounds = {
        "customer_age": (18, 120),
        "restaurant_rating": (0, 5),
        "order_hour": (0, 23),
        "refund_requested": (0, 1),
        "orders_last_90d": (0, None),
        "customer_tenure_days": (0, None),
    }
    for col in [
        "items_count",
        "order_value_inr",
        "avg_order_value_inr",
        "delivery_distance_km",
        "promised_eta_min",
        "actual_delivery_min",
        *bounds,
    ]:
        values = x[col] = pd.to_numeric(x[col])
        lo, hi = bounds.get(col, (0.001, None))
        if (
            not np.isfinite(values).all()
            or values.min() < lo
            or (hi and values.max() > hi)
        ):
            raise ValueError(f"Invalid {col}")
        if (
            col not in ("delivery_distance_km", "restaurant_rating")
            and (values % 1).any()
        ):
            raise ValueError(f"Expected whole numbers in {col}")
    if x.isna().any().any():
        raise ValueError("Missing required fields")
    x["is_high_value_order"] = outliers(x.order_value_inr)
    return x


def clean_tickets(raw, ids):
    t = raw.drop_duplicates().copy()
    t["ticket_text"] = t.ticket_text.str.strip()
    if (
        t.isna().any().any()
        or t.ticket_id.duplicated().any()
        or not t.ticket_text.str.len().gt(0).all()
        or not t.order_id.isin(ids).all()
        or not t.category.isin(LABELS).all()
    ):
        raise ValueError("Invalid ticket or order reference")
    return t


def read_orders(path=RAW / "orders.csv"):
    return pd.read_csv(path)


def read_tickets(path=RAW / "tickets.csv"):
    return pd.read_csv(path)


def audit_orders(df):
    return {
        "shape": df.shape,
        "dtypes": df.dtypes,
        "missing": df.isna().sum(),
        "duplicates": int(df.duplicated().sum()),
        "describe": df.describe(),
    }


def outliers(values):
    low, high = values.quantile([0.25, 0.75])
    span = 1.5 * (high - low)
    return (values < low - span) | (values > high + span)


def prepare():
    for directory in (CLEAN, DOC, MODELS):
        directory.mkdir(parents=True, exist_ok=True)
    raw = read_orders()
    result = audit_orders(raw)
    x = clean_orders(raw)
    tickets = clean_tickets(read_tickets(), x.order_id)
    tickets.to_csv(CLEAN / "tickets.csv", index=False)
    x.to_csv(CLEAN / "orders_clean.csv", index=False)
    columns = pd.DataFrame(
        {
            "raw type": result["dtypes"].astype(str),
            "raw nulls": result["missing"],
            "after deduplication": raw.drop_duplicates().isna().sum(),
            "clean nulls": x.isna().sum(),
        }
    )
    doc = f"""# Data audit

| Source | Rows | Columns | Exact duplicates |
|---|---:|---:|---:|
| Raw orders | {len(raw)} | {raw.shape[1]} | {result["duplicates"]} |
| Clean orders | {len(x)} | {x.shape[1]} | {x.duplicated().sum()} |
| Raw tickets | {len(read_tickets())} | {tickets.shape[1]} | {read_tickets().duplicated().sum()} |

Raw shape {result["shape"]}. The clean data covers {x.customer_id.nunique()} customers
and {x.refund_requested.sum()} requests ({x.refund_requested.mean():.3%}).

{columns.to_markdown()}

## Raw numeric description

{result["describe"].T.to_markdown(floatfmt=".5f")}

## Decisions

Keep the first identical record to avoid duplicate weight. Reject conflicting IDs,
broken ticket references and impossible ranges. Parse dates as DD-MM-YYYY.
Blank categories receive Unknown. Fill rating with 4.1, the generator's normal
mean, to give missing restaurants typical quality. Use 42 for missing age,
the rounded midpoint of the uniform adult range, to avoid inventing extreme ages.
Flag {x.is_high_value_order.sum()} orders outside the 1.5 IQR fences after deduplication.
Only {x.order_value_inr.ge(4500).sum()} reach the injected INR 4500 boundary.
Deleting all flagged orders would remove many genuine high-spend profiles.
Synthetic transactions may violate handbook limits. Treat those as observations.
Tickets link to random orders and cannot serve as refund labels.

## Features

Distance bands in km are near [0, 3], mid (3, 7] and far above 7.
Basic = 0, Silver = 1 and Gold = 2 preserve benefit order.
Alphabetical coding would place Gold below Silver, reversing their relative rank.
Nominal fields use one-hot indicators. Weekdays start at zero on Monday.
Signed delay preserves early deliveries. Positive delay, peak hours, baskets of
at least five and tenure capped at 400 days capture nonlinearities in this simulation.
Only training folds fit modelling scalers so held-out means cannot influence training.
Full-data cleaning statistics and unsupervised segmentation are known simplifications.
"""
    (DOC / "data_audit.md").write_text(doc, encoding="utf8")
    print(x.shape, x.is_high_value_order.sum())
    return x


if __name__ == "__main__":
    prepare()
