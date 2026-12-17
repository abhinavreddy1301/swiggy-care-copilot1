"""Features observable at delivery, before a refund request."""

import numpy as np
import pandas as pd

CATEGORIES = ["membership_level", "payment_mode", "city_tier"]
NUMERIC = [
    "delay_min",
    "delay_ratio",
    "peak",
    "rain",
    "orders_last_90d",
    "tenure_capped",
    "log_value",
    "relative_value",
    "delivery_distance_km",
    "restaurant_rating",
    "large_basket",
]
FIELDS = CATEGORIES + [
    "actual_delivery_min",
    "promised_eta_min",
    "order_hour",
    "weather",
    "orders_last_90d",
    "customer_tenure_days",
    "order_value_inr",
    "avg_order_value_inr",
    "delivery_distance_km",
    "restaurant_rating",
    "items_count",
]


def engineer(orders):
    x = orders[FIELDS].copy()
    x["restaurant_rating"] = pd.to_numeric(x.restaurant_rating).fillna(4.1)
    x["delay_min"] = (x.actual_delivery_min - x.promised_eta_min).clip(lower=0)
    x["delay_ratio"] = x.delay_min / x.promised_eta_min
    x["peak"] = x.order_hour.between(19, 22).astype(int)
    x["rain"] = x.weather.eq("Rain").astype(int)
    x["tenure_capped"] = x.customer_tenure_days.clip(upper=400)
    x["log_value"] = np.log1p(x.order_value_inr)
    x["relative_value"] = x.order_value_inr / x.avg_order_value_inr
    x["large_basket"] = x.items_count.ge(5).astype(int)
    if not np.isfinite(x[NUMERIC]).all().all():
        raise ValueError("Incomplete or non-finite features")
    return x[NUMERIC + CATEGORIES]
