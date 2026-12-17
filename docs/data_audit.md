# Data audit

| Source | Rows | Columns | Exact duplicates |
|---|---:|---:|---:|
| Raw orders | 4080 | 21 | 80 |
| Clean orders | 4000 | 22 | 0 |
| Raw tickets | 900 | 4 | 0 |

Raw shape (4080, 21). The clean data covers 1048 customers
and 427 requests (10.675%).

|                      | raw type   |   raw nulls |   after deduplication |   clean nulls |
|:---------------------|:-----------|------------:|----------------------:|--------------:|
| actual_delivery_min  | int64      |           0 |                     0 |             0 |
| avg_order_value_inr  | int64      |           0 |                     0 |             0 |
| city                 | object     |           0 |                     0 |             0 |
| city_tier            | object     |           0 |                     0 |             0 |
| cuisine_category     | object     |           0 |                     0 |             0 |
| customer_age         | float64    |         195 |                   189 |             0 |
| customer_id          | object     |           0 |                     0 |             0 |
| customer_tenure_days | int64      |           0 |                     0 |             0 |
| delivery_distance_km | float64    |           0 |                     0 |             0 |
| is_high_value_order  | nan        |         nan |                   nan |             0 |
| items_count          | int64      |           0 |                     0 |             0 |
| membership_level     | object     |           0 |                     0 |             0 |
| order_date           | object     |           0 |                     0 |             0 |
| order_hour           | int64      |           0 |                     0 |             0 |
| order_id             | object     |           0 |                     0 |             0 |
| order_value_inr      | int64      |           0 |                     0 |             0 |
| orders_last_90d      | int64      |           0 |                     0 |             0 |
| payment_mode         | object     |           0 |                     0 |             0 |
| promised_eta_min     | int64      |           0 |                     0 |             0 |
| refund_requested     | int64      |           0 |                     0 |             0 |
| restaurant_rating    | float64    |         169 |                   165 |             0 |
| weather              | object     |           0 |                     0 |             0 |

## Raw numeric description

|                      |      count |      mean |       std |       min |       25% |       50% |       75% |        max |
|:---------------------|-----------:|----------:|----------:|----------:|----------:|----------:|----------:|-----------:|
| order_hour           | 4080.00000 |  17.28333 |   3.78039 |  10.00000 |  14.00000 |  18.00000 |  20.00000 |   23.00000 |
| items_count          | 4080.00000 |   3.58922 |   1.58362 |   1.00000 |   2.00000 |   3.00000 |   5.00000 |    9.00000 |
| order_value_inr      | 4080.00000 | 397.34387 | 370.39971 |  95.00000 | 244.75000 | 312.00000 | 430.00000 | 8874.00000 |
| delivery_distance_km | 4080.00000 |   4.13203 |   2.36874 |   0.40000 |   2.40000 |   3.70000 |   5.40000 |   14.00000 |
| promised_eta_min     | 4080.00000 |  36.51225 |   9.91718 |  15.00000 |  29.00000 |  35.00000 |  42.00000 |   80.00000 |
| actual_delivery_min  | 4080.00000 |  50.95833 |  18.83966 |  13.00000 |  39.00000 |  49.00000 |  59.00000 |  290.00000 |
| restaurant_rating    | 3911.00000 |   4.08405 |   0.49188 |   2.50000 |   3.70000 |   4.10000 |   4.40000 |    5.00000 |
| customer_age         | 3885.00000 |  40.79768 |  13.88869 |  18.00000 |  28.00000 |  41.00000 |  53.00000 |   65.00000 |
| customer_tenure_days | 4080.00000 | 557.57353 | 293.42154 |   3.00000 | 417.75000 | 588.00000 | 755.00000 | 1309.00000 |
| orders_last_90d      | 4080.00000 |  10.91299 |   5.77506 |   1.00000 |   5.00000 |  13.00000 |  15.00000 |   22.00000 |
| avg_order_value_inr  | 4080.00000 | 370.72034 | 184.17425 | 156.00000 | 262.00000 | 298.50000 | 355.00000 |  963.00000 |
| refund_requested     | 4080.00000 |   0.10686 |   0.30898 |   0.00000 |   0.00000 |   0.00000 |   0.00000 |    1.00000 |

## Decisions

Keep the first identical record to avoid duplicate weight. Reject conflicting IDs,
broken ticket references and impossible ranges. Parse dates as DD-MM-YYYY.
Blank categories receive Unknown. Fill rating with 4.1, the generator's normal
mean, to give missing restaurants typical quality. Use 42 for missing age,
the rounded midpoint of the uniform adult range, to avoid inventing extreme ages.
Flag 410 orders outside the 1.5 IQR fences after deduplication.
Only 8 reach the injected INR 4500 boundary.
Deleting all flagged orders would remove many genuine high-spend profiles.
Synthetic transactions may violate handbook limits. Treat those as observations.
Tickets link to random orders and cannot serve as refund labels.

## Features

Distance bands in km are near [0, 3], mid (3, 7] and far above 7.
Basic = 0, Silver = 1 and Gold = 2 preserve benefit order.
Alphabetical coding would place Gold below Silver, reversing their relative rank.
Nominal fields use one-hot indicators. Weekdays start at zero on Monday.
Signed delay preserves early deliveries. Positive delay, peak hours, baskets of
at least five and tenure capped at 400 days capture nonlinearities in this simulation.
Only training folds fit modelling scalers so held-out means cannot influence training.
Full-data cleaning statistics and unsupervised segmentation are known simplifications.
