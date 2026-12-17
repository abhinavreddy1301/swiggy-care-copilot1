"""Deterministic order transformations shared by training and serving."""

import numpy as np
import pandas as pd

NOMINAL = ["city_tier", "cuisine_category", "payment_mode", "weather"]
LEVELS = {"Basic": 0, "Silver": 1, "Gold": 2}


def build_features(df):
    x = df.copy()
    dates = pd.to_datetime(x.order_date)
    x["order_month"] = dates.dt.month
    x["order_dayofweek"] = dates.dt.dayofweek
    x["is_weekend"] = dates.dt.dayofweek.ge(5)
    x["delay_min"] = x.actual_delivery_min - x.promised_eta_min
    x["delay_ratio"] = x.delay_min / x.promised_eta_min
    x["value_per_item"] = x.order_value_inr / x.items_count
    x["distance_band"] = pd.cut(
        x.delivery_distance_km,
        [0, 3, 7, np.inf],
        include_lowest=True,
        labels=["near", "mid", "far"],
    )
    x["membership_level_code"] = x.membership_level.map(LEVELS)
    if x[["membership_level_code", "distance_band"]].isna().any().any():
        raise ValueError("Unknown membership or invalid distance")
    x["peak"] = x.order_hour.between(19, 22).astype(int)
    x["large_basket"] = x.items_count.ge(5).astype(int)
    x["late_minutes"] = x.delay_min.clip(lower=0)
    x["tenure_capped"] = x.customer_tenure_days.clip(upper=400)
    return pd.get_dummies(x, columns=NOMINAL, dtype=int)


if __name__ == "__main__":
    from src.data import CLEAN

    table = build_features(pd.read_csv(CLEAN / "orders_clean.csv"))
    assert not table.isna().any().any()
    table.to_csv(CLEAN / "orders_features.csv", index=False)
    print(table.shape)
