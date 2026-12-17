import pandas as pd
import pytest

from src.data import CLEAN
from src.predict import predict_refund_risk
from src.train import split


def test_prediction():
    orders = pd.read_csv(CLEAN / "orders.csv")
    a, b = split(orders, 5)
    assert set(a.customer_id).isdisjoint(b.customer_id)
    rows = orders.head(3).to_dict("records")
    batch = predict_refund_risk(rows)
    assert len(batch) == 3 and batch[0] == predict_refund_risk(rows[0])
    assert all(
        0 <= r["probability"] <= 1 and r["prediction"] == (r["risk"] == "High")
        for r in batch
    )
    with pytest.raises(ValueError):
        predict_refund_risk(rows, medium=0.9, high=0.3)
