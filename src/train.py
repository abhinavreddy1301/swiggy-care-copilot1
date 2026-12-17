"""Select a refund alert model on validation F1 and evaluate once on held-out customers."""

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import CLEAN, DOC, MODELS, SEED
from src.features import CATEGORIES, NUMERIC, engineer
from src.segments import segment


def split(frame, n):
    splitter = StratifiedGroupKFold(n, shuffle=True, random_state=SEED)
    a, b = next(splitter.split(frame, frame.refund_requested, frame.customer_id))
    return frame.iloc[a], frame.iloc[b]


def evaluate(y, p, t):
    labels = p >= t
    return {
        "threshold": t,
        "accuracy": accuracy_score(y, labels),
        "precision": precision_score(y, labels, zero_division=0),
        "recall": recall_score(y, labels),
        "F1": f1_score(y, labels),
        "AUC": roc_auc_score(y, p),
        "matrix": confusion_matrix(y, labels).tolist(),
    }


def train():
    dev, test = split(pd.read_csv(CLEAN / "orders.csv"), 5)
    fit, val = split(dev, 4)
    profiles = segment(fit)
    models = {
        "Logistic": LogisticRegression(max_iter=1000, random_state=SEED),
        "Forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=5, random_state=SEED, n_jobs=2
        ),
    }
    try:
        from xgboost import XGBClassifier
    except ImportError:
        print("XGBoost unavailable")
    else:
        models["XGBoost"] = XGBClassifier(
            n_estimators=100,
            max_depth=3,
            learning_rate=0.05,
            random_state=SEED,
            n_jobs=2,
        )
    rows = {}
    pipelines = {}
    for name, model in models.items():
        prep = ColumnTransformer(
            [
                ("numeric", StandardScaler(), NUMERIC),
                ("category", OneHotEncoder(handle_unknown="ignore"), CATEGORIES),
            ]
        )
        pipe = make_pipeline(prep, model).fit(engineer(fit), fit.refund_requested)
        p = pipe.predict_proba(engineer(val))[:, 1]
        threshold = max(
            np.arange(5, 81) / 100, key=lambda t: f1_score(val.refund_requested, p >= t)
        )
        rows[name] = evaluate(val.refund_requested, p, threshold)
        pipelines[name] = pipe
    best = max(rows, key=lambda k: rows[k]["F1"])
    pipe = pipelines[best]
    t = float(rows[best]["threshold"])
    rows[best + " test"] = evaluate(
        test.refund_requested, pipe.predict_proba(engineer(test))[:, 1], t
    )
    scores = pd.DataFrame(rows).T
    scores.to_csv(MODELS / "evaluation.csv")
    importance = permutation_importance(
        pipe,
        engineer(val),
        val.refund_requested,
        scoring="roc_auc",
        random_state=SEED,
        n_repeats=5,
    )
    ranks = pd.Series(
        importance.importances_mean, index=engineer(val).columns, name="AUC drop"
    ).sort_values(ascending=False)
    ranks.to_csv(MODELS / "importance.csv")
    joblib.dump((pipe, t), MODELS / "refund.joblib", compress=3)
    registry = f"""# Model registry · seed {SEED}

- refund.joblib stores the fitted {best} pipeline and alert threshold {t:.2f}.
  Input schema in src.features, output probability of refund_requested=1.
  See evaluation.csv and importance.csv. Rebuild with python -m src.train.
- segments.joblib stores standardized customer KMeans on src.segments.PROFILE.
- tickets.joblib stores character TF-IDF, MiniLM transform and six-way logistic regression. Rebuild with python -m src.text.
"""
    (MODELS / "model_registry.md").write_text(registry, encoding="utf8")
    report = f"""# Refund request prediction at delivery

Flag orders for review once actual delivery time is known. Identifiers, age, tickets
and outcomes are excluded. Use lateness and fraction of promised time overdue,
rain, city tier and evening peak (19–22) for delivery context. Include distance,
rating, five-plus item baskets, payment, membership, frequency, tenure capped at
400 days (synthetic plateau), log price and price relative to usual spend.

## Customer segments

Standardized frequency, typical spend and tenure distinguish the three simulated
customer profiles. KMeans uses one row per training customer. These descriptive
segments stay outside the classifier to avoid duplicating customer features.

{profiles.to_markdown(floatfmt=".2f")}

## Comparison

Stratified group splits by customer, seed {SEED}. Fit {len(fit)}, validation {len(val)},
test {len(test)}. Scaling and one-hot encoding fit only on training rows.
Search thresholds 0.05 to 0.80 by 0.01 on validation F1. Recall measures coverage
of requests. Precision limits unnecessary reviews. F1 gives both a voice under
class imbalance. Matrices are [[TN, FP], [FN, TP]]. AUC is ROC-AUC.

{scores.astype({c: float for c in scores if c != "matrix"}).to_markdown(floatfmt=".4f")}

Selected **{best}** on validation F1. Only the last row uses test data.
High starts at {t:.3f}, Medium at {t / 2:.3f} (half the alert threshold as a
watch band), Low below that. Override both via predict_refund_risk.
Only the high cutoff determines the binary prediction.

## Validation permutation importance

Mean decline in ROC-AUC over five shuffles. Correlated features can hide
importance. Negative values indicate no reliable gain on this split.

{ranks.to_frame().to_markdown(floatfmt=".4f")}

Synthetic labels are stochastic. Probabilities have no external calibration.
Results depend on the split and cannot establish eligibility or causal effects.
"""
    (DOC / "modelling_report.md").write_text(report, encoding="utf8")
    print(scores.to_string())


if __name__ == "__main__":
    train()
