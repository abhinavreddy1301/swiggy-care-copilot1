"""Reporting only. Never use these held-out diagnostics for model selection."""

import pandas as pd
from sklearn.inspection import permutation_importance

from src.data import MODELS, SEED


def diagnostics(models, logistic, x, y, xt, yt, p, t, test):
    l1 = logistic(1).fit(x, y)[-1].coef_[0]
    l2 = models["Logistic"][-1].coef_[0]
    forest = models["Forest"]
    importance = pd.DataFrame(
        {"impurity": forest.feature_importances_}, index=x.columns
    )
    perm = permutation_importance(
        forest, xt, yt, scoring="roc_auc", n_repeats=10, random_state=SEED
    )
    importance["AUC drop"] = perm.importances_mean
    importance["shuffle SD"] = perm.importances_std
    top = importance.nlargest(10, "impurity")
    top.to_csv(MODELS / "importance.csv")
    weak = top.index[top["AUC drop"] <= top["shuffle SD"]].tolist()
    comparison = {}
    for group, value in [("Metro", 1), ("Tier-2", 0)]:
        mask = test.city_tier_Metro.eq(value)
        actual = yt[mask].to_numpy() == 1
        risky = p[mask] >= t
        tp = (actual & risky).sum()
        comparison[group] = [
            len(actual),
            actual.sum(),
            risky.mean(),
            tp / max(1, actual.sum()),
            tp / max(1, risky.sum()),
            (risky & ~actual).sum() / (~actual).sum(),
        ]
    groups = pd.DataFrame(
        comparison,
        index=[
            "orders",
            "positives",
            "risk share",
            "recall",
            "precision",
            "false positive rate",
        ],
    )
    groups.to_csv(MODELS / "fairness.csv")
    gaps = (groups.Metro - groups["Tier-2"]).abs().iloc[2:]
    decisions = pd.DataFrame(
        {
            "absolute gap": gaps,
            "within 0.05": gaps.le(0.05),
            "mitigation if exceeded": [
                "Audit tier proxies and recalibrate",
                "Weight missed Tier-2 requests during fitting",
                "Calibrate scores on balanced tier samples",
                "Review alerts for systematic false alarms",
            ],
        },
        index=gaps.index,
    )
    return f"""
## Regularization

Both standardized fits use liblinear (supports L1) at C = 1. L2 zeros
{(l2 == 0).sum()}, L1 zeros {(l1 == 0).sum()}. L1 removes {", ".join(x.columns[l1 == 0]) or "no features"}.

## Forest explanation

Untuned forest out-of-bag accuracy {forest.oob_score_:.6f}. Top ten by impurity
with test permutation ROC AUC decreases over ten shuffles, for explanation only.

{top.to_markdown(floatfmt=".6f")}

Lateness and rating capture delays and restaurant experience, both plausible drivers of requests.
Continuous spend and distance can attract splits simply because they offer many cut points.
No clear positive signal above one shuffle SD for {", ".join(weak) or "none"}.
Correlated predictors can mask each other so this is a diagnostic, not a causal test.

## Fairness at {t}

{groups.to_markdown(floatfmt=".6f")}

{decisions.to_markdown(floatfmt=".6f")}

Use five percentage points as an illustrative review tolerance. True means
provisionally acceptable, False calls for investigation. The small Tier-2
positive count makes these gaps indicative only. Risk share measures demographic
parity. Equalized odds compares recall and false positive rate. Precision
additionally describes how often an alert is correct.
"""
