# Refund request prediction at delivery

Flag orders for review once actual delivery time is known. Identifiers, age, tickets
and outcomes are excluded. Use lateness and fraction of promised time overdue,
rain, city tier and evening peak (19–22) for delivery context. Include distance,
rating, five-plus item baskets, payment, membership, frequency, tenure capped at
400 days (synthetic plateau), log price and price relative to usual spend.

## Customer segments

Standardized frequency, typical spend and tenure distinguish the three simulated
customer profiles. KMeans uses one row per training customer. These descriptive
segments stay outside the classifier to avoid duplicating customer features.

|   segment |   orders_last_90d |   avg_order_value_inr |   customer_tenure_days |   customers |
|----------:|------------------:|----------------------:|-----------------------:|------------:|
|         0 |              2.23 |                326.07 |                  58.57 |      204.00 |
|         1 |             13.93 |                279.35 |                 707.85 |      258.00 |
|         2 |              5.14 |                742.69 |                 519.12 |      156.00 |

## Comparison

Stratified group splits by customer, seed 2604. Fit 2399, validation 799,
test 802. Scaling and one-hot encoding fit only on training rows.
Search thresholds 0.05 to 0.80 by 0.01 on validation F1. Recall measures coverage
of requests. Precision limits unnecessary reviews. F1 gives both a voice under
class imbalance. Matrices are [[TN, FP], [FN, TP]]. AUC is ROC-AUC.

|               |   threshold |   accuracy |   precision |   recall |     F1 |    AUC | matrix                |
|:--------------|------------:|-----------:|------------:|---------:|-------:|-------:|:----------------------|
| Logistic      |      0.1800 |     0.8661 |      0.3830 |   0.4235 | 0.4022 | 0.7645 | [[656, 58], [49, 36]] |
| Forest        |      0.2300 |     0.8786 |      0.4118 |   0.3294 | 0.3660 | 0.7096 | [[674, 40], [57, 28]] |
| XGBoost       |      0.1800 |     0.8523 |      0.3514 |   0.4588 | 0.3980 | 0.7471 | [[642, 72], [46, 39]] |
| Logistic test |      0.1800 |     0.8379 |      0.3333 |   0.5116 | 0.4037 | 0.7620 | [[628, 88], [42, 44]] |

Selected **Logistic** on validation F1. Only the last row uses test data.
High starts at 0.180, Medium at 0.090 (half the alert threshold as a
watch band), Low below that. Override both via predict_refund_risk.
Only the high cutoff determines the binary prediction.

## Validation permutation importance

Mean decline in ROC-AUC over five shuffles. Correlated features can hide
importance. Negative values indicate no reliable gain on this split.

|                      |   AUC drop |
|:---------------------|-----------:|
| delay_min            |     0.1746 |
| restaurant_rating    |     0.0543 |
| tenure_capped        |     0.0041 |
| log_value            |     0.0028 |
| orders_last_90d      |     0.0026 |
| large_basket         |     0.0025 |
| peak                 |     0.0005 |
| city_tier            |     0.0003 |
| membership_level     |    -0.0000 |
| delay_ratio          |    -0.0001 |
| delivery_distance_km |    -0.0004 |
| payment_mode         |    -0.0013 |
| rain                 |    -0.0019 |
| relative_value       |    -0.0047 |

Synthetic labels are stochastic. Probabilities have no external calibration.
Results depend on the split and cannot establish eligibility or causal effects.
