import pandas as pd
import pytest

from src.data import RAW, clean_orders, clean_tickets
from src.features import build_features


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
    out = build_features(clean_orders(x))
    assert out.iloc[0][
        ["delay_min", "delay_ratio", "peak", "weather_Rain"]
    ].tolist() == [
        20,
        0.5,
        1,
        1,
    ]
    assert {"order_id", "customer_id", "refund_requested"} <= set(out)
    clean = clean_orders(pd.read_csv(RAW / "orders.csv"))
    assert clean.is_high_value_order.sum() == 410
    f = build_features(clean)
    assert not f.distance_band.isna().any()
    assert (f.delay_min == clean.actual_delivery_min - clean.promised_eta_min).all()
    assert f.groupby("membership_level").membership_level_code.first().to_dict() == {
        "Basic": 0,
        "Silver": 1,
        "Gold": 2,
    }
