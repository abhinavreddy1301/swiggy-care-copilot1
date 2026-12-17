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
