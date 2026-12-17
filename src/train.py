"""Rank models on training-fold AUC and report the prescribed test diagnostics."""

from datetime import date

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_score,
    GridSearchCV,
    RandomizedSearchCV,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from src.data import CLEAN, DOC, MODELS, SEED
from src.diagnostics import diagnostics

FEATURES = [
    "late_minutes",
    "restaurant_rating",
    "large_basket",
    "payment_mode_Wallet",
    "tenure_capped",
    "delay_ratio",
    "order_hour",
    "delivery_distance_km",
    "order_value_inr",
    "membership_level_code",
    "weather_Rain",
    "orders_last_90d",
    "avg_order_value_inr",
]
CV = StratifiedKFold(5, shuffle=True, random_state=SEED)


def design(table):
    """Align sparse dummy columns for a single order or a whole dataset."""
    matrix = pd.get_dummies(table, columns=["segment"], dtype=int)
    return matrix.reindex(
        columns=FEATURES + ["segment_0", "segment_1", "segment_2"], fill_value=0
    )


def split():
    orders = pd.read_csv(CLEAN / "orders_model.csv")
    return train_test_split(
        orders, test_size=0.2, random_state=SEED, stratify=orders.refund_requested
    )


def metrics(y, p, t=0.5):
    flag = p >= t
    tn, fp, fn, tp = confusion_matrix(y, flag, labels=[0, 1]).ravel()
    return dict(
        TN=tn,
        FP=fp,
        FN=fn,
        TP=tp,
        precision=precision_score(y, flag, zero_division=0),
        recall=recall_score(y, flag, zero_division=0),
        F1=f1_score(y, flag, zero_division=0),
    )


def logistic(l1=0):
    return make_pipeline(
        StandardScaler(),
        LogisticRegression(
            solver="liblinear", l1_ratio=l1, C=1, max_iter=2000, random_state=SEED
        ),
    )


def fit_models(x, y):
    models = {
        "Logistic": logistic(),
        "Forest": RandomForestClassifier(
            random_state=SEED, n_estimators=100, oob_score=True
        ),
        "XGB": XGBClassifier(random_state=SEED, n_estimators=100, n_jobs=1),
    }
    cv = {}
    for name, m in models.items():
        scores = cross_val_score(m, x, y, cv=CV, scoring="roc_auc")
        cv[name] = (scores.mean(), scores.std())
        m.fit(x, y)
    searches = {
        "Forest tuned": GridSearchCV(
            models["Forest"],
            {"max_depth": [3, 6, None], "min_samples_leaf": [1, 5, 15]},
            cv=CV,
            scoring="roc_auc",
        ),
        "XGB tuned": RandomizedSearchCV(
            models["XGB"],
            {
                "max_depth": [2, 3, 5],
                "learning_rate": [0.025, 0.05, 0.1],
                "min_child_weight": [1, 5, 10],
            },
            n_iter=8,
            random_state=SEED,
            cv=CV,
            scoring="roc_auc",
        ),
    }
    tuning = []
    for name, search in searches.items():
        search.fit(x, y)
        models[name] = search.best_estimator_
        cv[name] = (
            search.best_score_,
            search.cv_results_["std_test_score"][search.best_index_],
        )
        tuning.append(
            [
                name,
                len(search.cv_results_["params"]),
                search.best_params_,
                search.best_score_,
            ]
        )
    return (
        models,
        cv,
        pd.DataFrame(
            tuning, columns=["search", "combinations", "best_params_", "CV AUC"]
        ),
    )


def train():
    train_set, test = split()
    x, y = design(train_set), train_set.refund_requested
    xt, yt = design(test), test.refund_requested
    models, cv, tuning = fit_models(x, y)
    baseline = max((n for n in models if "tuned" not in n), key=lambda n: cv[n][0])
    winner = max(models, key=lambda n: cv[n][0])
    rows = {}
    for name, m in models.items():
        p = m.predict_proba(xt)[:, 1]
        tr = roc_auc_score(y, m.predict_proba(x)[:, 1])
        gap = tr - cv[name][0]
        rows[name] = {
            **metrics(yt, p),
            "test AUC": roc_auc_score(yt, p),
            "train AUC": tr,
            "CV mean": cv[name][0],
            "CV std": cv[name][1],
            "gap": gap,
            "overfit concern": "yes" if gap > 0.03 else "low",
        }
    scores = pd.DataFrame(rows).T
    scores.to_csv(MODELS / "evaluation.csv")
    p = models[winner].predict_proba(xt)[:, 1]
    costs = pd.DataFrame(
        {t: metrics(yt, p, t) for t in [0.2, 0.3, 0.4, 0.5]}
    ).T.rename_axis("threshold")
    costs["INR"] = 15 * costs.FP + 120 * costs.FN
    threshold = float(costs.INR.idxmin())
    costs.to_csv(MODELS / "costs.csv")
    registry = []
    for version, name in [("v1", baseline), ("v2", winner)]:
        file = f"model_{version}.pkl"
        joblib.dump(models[name], MODELS / file, compress=3)
        params = models[name].get_params()
        key = {
            k: v
            for k, v in params.items()
            if k
            in [
                "n_estimators",
                "max_depth",
                "learning_rate",
                "min_samples_leaf",
                "min_child_weight",
                "logisticregression__C",
                "logisticregression__solver",
            ]
        }
        registry.append(
            [
                file,
                "data/processed/orders_model.csv",
                name,
                key,
                rows[name]["test AUC"],
                rows[name]["F1"],
                date.today(),
            ]
        )
    reg = pd.DataFrame(
        registry,
        columns=[
            "file",
            "data",
            "model",
            "parameters",
            "test AUC",
            "F1 at 0.5",
            "training date",
        ],
    )
    (MODELS / "model_registry.md").write_text(
        "# Refund models\n\n"
        + reg.to_markdown(index=False, floatfmt=".6f")
        + f"\n\nBoth selected by training CV AUC. v1 covers untuned candidates and v2 includes searches. They can coincide. Serving uses v2 at {threshold}.\n",
        encoding="utf8",
    )
    counts = pd.DataFrame({"train": y.value_counts(), "test": yt.value_counts()})
    cm = pd.DataFrame(
        confusion_matrix(yt, models["Logistic"].predict(xt)),
        index=["Actual 0", "Actual 1"],
        columns=["Predicted 0", "Predicted 1"],
    )
    report = f"""# Refund risk at delivery

{(CLEAN / "segments.md").read_text(encoding="utf8")}
## Split and baselines

80/20 stratified order split with seed 42. Customer IDs may recur across sets.
Use delivery, basket, customer history, weather and wallet features plus one-hot
segment. Exclude IDs and target. The logistic scaler fits inside each training fold.

{counts.to_markdown()}

Always predicting no request gives {(yt == 0).mean():.4%} accuracy.
The majority class dominates this score. This rule misses every request.
ROC AUC measures ranking across thresholds without rewarding a fixed majority decision.

### Standardized logistic confusion matrix

{cm.to_markdown()}

## Five stratified training folds and test results

All confusion counts and classification metrics below use 0.5 on test.
Gap is training AUC minus mean CV AUC. Gaps over 0.03 flag possible overfitting
as a diagnostic heuristic. CV standard deviations use the population formula.

{scores.to_markdown(floatfmt=".6f")}

GridSearchCV enumerated the forest grid. RandomizedSearchCV sampled eight XGB combinations.
Test rows for tuned models use best_estimator_.

{tuning.to_markdown(index=False, floatfmt=".6f")}

Best untuned model {baseline}. Champion **{winner}** chosen by highest mean
training CV ROC AUC across all five candidates before examining test outcomes.

## Decision cost

INR 15 per false positive and INR 120 per false negative.

{costs.to_markdown(floatfmt=".5f")}

RISK_THRESHOLD = {threshold}. Selecting the minimum cost on test as requested
makes that cost optimistic and calls for a fresh evaluation before operational use.
"""
    report += diagnostics(models, logistic, x, y, xt, yt, p, threshold, test)
    (DOC / "modelling_report.md").write_text(report, encoding="utf8")
    print(report)


if __name__ == "__main__":
    train()
