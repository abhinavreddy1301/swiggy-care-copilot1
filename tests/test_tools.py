from src import tools


def test_boundaries():
    assert [tools.compensation(d) for d in [-1, 29, 30, 59, 60]] == [0, 0, 50, 50, 100]
    for key, delay, amount in [
        (266, 104, 100),
        (47, 58, 50),
        (9, 30, 50),
        (1, 29, 0),
        (2, 8, 0),
    ]:
        oid = f"ORD{key:06}"
        assert tools.get_order_details(oid)["delay_min"] == delay
        assert tools.check_delay_compensation(oid) == {
            "delay_min": delay,
            "amount_inr": amount,
            "policy_id": "P01",
        }
    for bad in ["ORD999999", "ORD12", None]:
        for tool in (
            tools.get_order_details,
            tools.check_delay_compensation,
            tools.predict_refund_risk,
        ):
            assert "error" in tool(bad)
