# Refund risk at delivery

## Customer segmentation

Standardize three customer features for 1048 unique customers, seed 42.
Join labels many-to-one by customer ID. Refund rate is computed over orders.

|   K |    inertia |   silhouette |
|----:|-----------:|-------------:|
|   2 | 1473.63382 |      0.53369 |
|   3 |  465.90615 |      0.70005 |
|   4 |  362.44799 |      0.58247 |
|   5 |  305.21872 |      0.57772 |
|   6 |  260.35456 |      0.49170 |

K = 3 maximizes silhouette, indicating good separation.
The large inertia drop to this elbow gives way to smaller reductions, so extra
clusters buy little compactness. Full-data unsupervised profiles are a simplification.

|   segment |   orders_last_90d |   avg_order_value_inr |   customer_tenure_days |   customers |   refund rate | profile           |
|----------:|------------------:|----------------------:|-----------------------:|------------:|--------------:|:------------------|
|         0 |           2.22131 |             325.94809 |               60.98634 |         366 |       0.11407 | New occasional    |
|         1 |          14.00485 |             278.58495 |              704.57282 |         412 |       0.09904 | Frequent regulars |
|         2 |           5.12222 |             740.00370 |              510.99259 |         270 |       0.12778 | Premium baskets   |

## Split and baselines

80/20 stratified order split with seed 42. Customer IDs may recur across sets.
Use delivery, basket, customer history, weather and wallet features plus one-hot
segment. Exclude IDs and target. The logistic scaler fits inside each training fold.

|   refund_requested |   train |   test |
|-------------------:|--------:|-------:|
|                  0 |    2858 |    715 |
|                  1 |     342 |     85 |

Always predicting no request gives 89.3750% accuracy.
The majority class dominates this score. This rule misses every request.
ROC AUC measures ranking across thresholds without rewarding a fixed majority decision.

### Standardized logistic confusion matrix

|          |   Predicted 0 |   Predicted 1 |
|:---------|--------------:|--------------:|
| Actual 0 |           713 |             2 |
| Actual 1 |            66 |            19 |

## Five stratified training folds and test results

All confusion counts and classification metrics below use 0.5 on test.
Gap is training AUC minus mean CV AUC. Gaps over 0.03 flag possible overfitting
as a diagnostic heuristic. CV standard deviations use the population formula.

|              |         TN |        FP |        FN |        TP |   precision |   recall |       F1 |   test AUC |   train AUC |   CV mean |   CV std |      gap | overfit concern   |
|:-------------|-----------:|----------:|----------:|----------:|------------:|---------:|---------:|-----------:|------------:|----------:|---------:|---------:|:------------------|
| Logistic     | 713.000000 |  2.000000 | 66.000000 | 19.000000 |    0.904762 | 0.223529 | 0.358491 |   0.795886 |    0.782372 |  0.770985 | 0.023440 | 0.011387 | low               |
| Forest       | 712.000000 |  3.000000 | 68.000000 | 17.000000 |    0.850000 | 0.200000 | 0.323810 |   0.755689 |    1.000000 |  0.720779 | 0.023340 | 0.279221 | yes               |
| XGB          | 703.000000 | 12.000000 | 64.000000 | 21.000000 |    0.636364 | 0.247059 | 0.355932 |   0.729083 |    1.000000 |  0.686559 | 0.020428 | 0.313441 | yes               |
| Forest tuned | 714.000000 |  1.000000 | 71.000000 | 14.000000 |    0.933333 | 0.164706 | 0.280000 |   0.788318 |    0.849942 |  0.764016 | 0.028577 | 0.085926 | yes               |
| XGB tuned    | 715.000000 |  0.000000 | 70.000000 | 15.000000 |    1.000000 | 0.176471 | 0.300000 |   0.797869 |    0.812611 |  0.770938 | 0.031647 | 0.041673 | yes               |

GridSearchCV enumerated the forest grid. RandomizedSearchCV sampled eight XGB combinations.
Test rows for tuned models use best_estimator_.

| search       |   combinations | best_params_                                                   |   CV AUC |
|:-------------|---------------:|:---------------------------------------------------------------|---------:|
| Forest tuned |              9 | {'max_depth': 6, 'min_samples_leaf': 15}                       | 0.764016 |
| XGB tuned    |              8 | {'min_child_weight': 1, 'max_depth': 2, 'learning_rate': 0.05} | 0.770938 |

Best untuned model Logistic. Champion **Logistic** chosen by highest mean
training CV ROC AUC across all five candidates before examining test outcomes.

## Decision cost

INR 15 per false positive and INR 120 per false negative.

|   threshold |        TN |       FP |       FN |       TP |   precision |   recall |      F1 |        INR |
|------------:|----------:|---------:|---------:|---------:|------------:|---------:|--------:|-----------:|
|     0.20000 | 654.00000 | 61.00000 | 50.00000 | 35.00000 |     0.36458 |  0.41176 | 0.38674 | 6915.00000 |
|     0.30000 | 697.00000 | 18.00000 | 57.00000 | 28.00000 |     0.60870 |  0.32941 | 0.42748 | 7110.00000 |
|     0.40000 | 711.00000 |  4.00000 | 63.00000 | 22.00000 |     0.84615 |  0.25882 | 0.39640 | 7620.00000 |
|     0.50000 | 713.00000 |  2.00000 | 66.00000 | 19.00000 |     0.90476 |  0.22353 | 0.35849 | 7950.00000 |

RISK_THRESHOLD = 0.2. Selecting the minimum cost on test as requested
makes that cost optimistic and calls for a fresh evaluation before operational use.

## Regularization

Both standardized fits use liblinear (supports L1) at C = 1. L2 zeros
0, L1 zeros 4. L1 removes tenure_capped, delay_ratio, segment_1, segment_2.

## Forest explanation

Untuned forest out-of-bag accuracy 0.900625. Top ten by impurity
with test permutation ROC AUC decreases over ten shuffles, for explanation only.

|                      |   impurity |   AUC drop |   shuffle SD |
|:---------------------|-----------:|-----------:|-------------:|
| delay_ratio          |   0.195421 |   0.053309 |     0.017259 |
| late_minutes         |   0.157208 |   0.045320 |     0.019225 |
| delivery_distance_km |   0.111649 |  -0.006398 |     0.010548 |
| order_value_inr      |   0.109124 |  -0.000281 |     0.009737 |
| avg_order_value_inr  |   0.106904 |   0.005106 |     0.012881 |
| restaurant_rating    |   0.086883 |   0.033553 |     0.012645 |
| orders_last_90d      |   0.066207 |   0.012311 |     0.009903 |
| order_hour           |   0.061430 |  -0.002025 |     0.012169 |
| tenure_capped        |   0.033261 |  -0.003845 |     0.004814 |
| large_basket         |   0.018685 |   0.000237 |     0.004057 |

Lateness and rating capture delays and restaurant experience, both plausible drivers of requests.
Continuous spend and distance can attract splits simply because they offer many cut points.
No clear positive signal above one shuffle SD for delivery_distance_km, order_value_inr, avg_order_value_inr, order_hour, tenure_capped, large_basket.
Correlated predictors can mask each other so this is a diagnostic, not a causal test.

## Fairness at 0.2

|                     |      Metro |     Tier-2 |
|:--------------------|-----------:|-----------:|
| orders              | 634.000000 | 166.000000 |
| positives           |  67.000000 |  18.000000 |
| risk share          |   0.105678 |   0.174699 |
| recall              |   0.402985 |   0.444444 |
| precision           |   0.402985 |   0.275862 |
| false positive rate |   0.070547 |   0.141892 |

|                     |   absolute gap | within 0.05   | mitigation if exceeded                       |
|:--------------------|---------------:|:--------------|:---------------------------------------------|
| risk share          |       0.069021 | False         | Audit tier proxies and recalibrate           |
| recall              |       0.041459 | True          | Weight missed Tier-2 requests during fitting |
| precision           |       0.127123 | False         | Calibrate scores on balanced tier samples    |
| false positive rate |       0.071345 | False         | Review alerts for systematic false alarms    |

Use five percentage points as an illustrative review tolerance. True means
provisionally acceptable, False calls for investigation. The small Tier-2
positive count makes these gaps indicative only. Risk share measures demographic
parity. Equalized odds compares recall and false positive rate. Precision
additionally describes how often an alert is correct.
