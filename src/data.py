"""Validate raw inputs, export clean copies and generate descriptive reports."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.features import engineer

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
CLEAN = ROOT / "data/processed"
DOC = ROOT / "docs"
MODELS = ROOT / "models"
SEED = 2604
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


def prepare():
    CLEAN.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(exist_ok=True)
    MODELS.mkdir(exist_ok=True)
    orders, tickets = [
        pd.read_csv(RAW / name) for name in ("orders.csv", "tickets.csv")
    ]
    x = clean_orders(orders)
    t = clean_tickets(tickets, x.order_id)
    audit = "# Data audit\n"
    for name, raw, clean in [("orders", orders, x), ("tickets", tickets, t)]:
        clean.to_csv(CLEAN / f"{name}.csv", index=False)
        audit += f"\n## {name}\n\nRaw {raw.shape}, exact duplicates removed {raw.duplicated().sum()}, final {clean.shape}.\n\n"
        audit += (
            pd.DataFrame(
                {
                    "raw nulls": raw.isna().sum(),
                    "final nulls": clean.isna().sum(),
                    "final type": clean.dtypes.astype(str),
                }
            ).to_markdown()
            + "\n"
        )
    audit += f"""
Dates parsed day first and exported in ISO format. Fixed synthetic defaults avoid
estimating statistics on holdout rows. Age uses the rounded midpoint (42, excluded
from prediction), rating the generator mean (4.1). Blank categories become Unknown.
Conflicting IDs, missing required fields, invalid numeric ranges and broken ticket
links fail preparation. No such failures remained.
Retained {x.order_value_inr.ge(4500).sum()} values at or above INR 4500 (generator injection
boundary). These are valid stress cases. Log value reduces skew.
Ticket order links are randomly assigned and cannot label refund outcomes.
"""
    (DOC / "data_audit.md").write_text(audit, encoding="utf8")
    x["delay_min"] = engineer(x).delay_min
    x["delay band (min)"] = pd.cut(
        x.delay_min, [-1, 0, 29, 59, np.inf], labels=["on time", "1-29", "30-59", "60+"]
    )
    eda = (
        "# Refund requests\n\n"
        + x.refund_requested.value_counts().to_frame("orders").to_markdown()
    )
    eda += f"\n\nOverall request rate {x.refund_requested.mean():.2%}. Associations are descriptive.\n"
    for col in ["city", "payment_mode", "membership_level", "delay band (min)"]:
        table = x.groupby(col, observed=True).refund_requested.agg(
            ["size", "sum", "mean"]
        )
        eda += f"\n## {col}\n\n" + table.to_markdown(floatfmt=".4f") + "\n"
        eda += f"\nHighest observed rate for {table['mean'].idxmax()} ({table['mean'].max():.2%}). Compare sample sizes before interpreting differences.\n"
    eda += "\n## Numerical summary\n\n" + x.describe(include=np.number).T.to_markdown(
        floatfmt=".2f"
    )
    eda += f"\n\nMedian delay {x.delay_min.median()} min versus maximum {x.delay_min.max()} min. Long delays make the mean sensitive to extreme orders.\n"
    (DOC / "eda_findings.md").write_text(eda, encoding="utf8")


if __name__ == "__main__":
    prepare()
