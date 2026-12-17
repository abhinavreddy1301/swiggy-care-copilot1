"""Compare raw and cleaned summaries so denominators are explicit."""

from src.data import DOC, clean_orders, outliers, read_orders


def describe(df):
    numeric = df[
        [
            "order_value_inr",
            "delivery_distance_km",
            "actual_delivery_min",
            "restaurant_rating",
        ]
    ]
    table = numeric.describe().T[["min", "25%", "50%", "75%", "max"]]
    table["skew"] = numeric.skew()
    table["outliers"] = numeric.apply(lambda x: outliers(x).sum())
    corr = (
        df.select_dtypes("number")
        .corr()["refund_requested"]
        .sort_values(key=abs, ascending=False)
    )
    report = f"""
{table.to_markdown(floatfmt=".5f")}

{table["skew"].abs().idxmax()} has the largest absolute sample skewness.
The long positive tail pulls the mean above the median.
Outlier bounds are Q1 − 1.5 × IQR and Q3 + 1.5 × IQR. Missing cells are skipped.

### Pearson correlation with refund_requested

{corr.to_frame("r").to_markdown(floatfmt=".6f")}
"""
    for name in ["city_tier", "payment_mode", "weather", "city", "membership_level"]:
        groups = df.groupby(name).refund_requested.agg(["size", "sum"])
        groups["rate %"] = 100 * groups["sum"] / groups["size"]
        report += f"\n### {name}\n\n" + groups.to_markdown(floatfmt=".3f") + "\n"
    return report


if __name__ == "__main__":
    raw = read_orders()
    clean = clean_orders(raw)
    report = "# Exploratory analysis\n\n## Raw observations\n" + describe(raw)
    report += "\n## Clean unique orders\n" + describe(clean)
    bands = clean.groupby(
        (clean.actual_delivery_min - clean.promised_eta_min).ge(30)
    ).refund_requested.agg(["size", "mean"])
    report += "\n### Delay at least 30 minutes\n\n" + bands.to_markdown(floatfmt=".4f")
    report += "\n\nLate deliveries show a higher request rate. These group differences describe this simulation and do not prove causality.\n"
    (DOC / "eda_findings.md").write_text(report, encoding="utf8")
