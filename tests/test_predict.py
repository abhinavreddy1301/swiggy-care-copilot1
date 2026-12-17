import numpy as np
import pandas as pd
import pytest

from src.data import CLEAN, MODELS
from src.predict import RISK_THRESHOLD, load_model, predict_batch, predict_one
from src.train import design, split


def test_prediction(tmp_path):
    path = CLEAN / "orders_clean.csv"
    orders = pd.read_csv(path).drop(columns="refund_requested")
    train, test = split()
    assert (len(train), len(test), test.refund_requested.sum()) == (3200, 800, 85)
    assert load_model("v1") and load_model("v2")
    output = tmp_path / "scored.csv"
    batch = predict_batch(path, output)
    single = [predict_one(row) for row in orders.head(20).to_dict("records")]
    np.testing.assert_allclose(batch[:20], single, atol=1e-9, rtol=0)
    np.testing.assert_allclose(
        batch[test.index],
        load_model().predict_proba(design(test))[:, 1],
        atol=1e-9,
        rtol=0,
    )
    result = pd.read_csv(output)
    np.testing.assert_allclose(result.probability, batch, atol=1e-6, rtol=0)
    assert (result.flag == (batch >= RISK_THRESHOLD)).all()
    assert RISK_THRESHOLD == pd.read_csv(MODELS / "costs.csv", index_col=0).INR.idxmin()
    with pytest.raises(ValueError):
        predict_one(dict(orders.iloc[0], customer_id="unknown"))
