import pandas as pd
import pytest

from src.data import RAW, clean_orders, clean_tickets
from src.features import engineer


def test_clean():
    raw = pd.read_csv(RAW / "orders.csv")
    x = clean_orders(raw)
    assert len(raw) - len(x) == 80 and len(x) == 4000
    assert not x.isna().any().any() and x.order_id.is_unique
    assert len(clean_tickets(pd.read_csv(RAW / "tickets.csv"), x.order_id)) == 900
    row = raw.iloc[:1].assign(restaurant_rating=None, customer_age=None, city=None)
    clean = clean_orders(row).iloc[0]
    assert (clean.restaurant_rating, clean.customer_age, clean.city) == (
        4.1,
        42,
        "Unknown",
    )
    with pytest.raises(ValueError):
        clean_orders(row.assign(order_hour=25))


def test_features():
    x = pd.read_csv(RAW / "orders.csv", nrows=1).assign(
        actual_delivery_min=60, promised_eta_min=40, weather="Rain", order_hour=22
    )
    out = engineer(x)
    assert out.iloc[0][["delay_min", "delay_ratio", "peak", "rain"]].tolist() == [
        20,
        0.5,
        1,
        1,
    ]
    assert not {"order_id", "customer_id", "refund_requested"} & set(out)
