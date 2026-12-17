# Refund requests

|   refund_requested |   orders |
|-------------------:|---------:|
|                  0 |     3573 |
|                  1 |      427 |

Overall request rate 10.67%. Associations are descriptive.

## city

| city       |     size |     sum |   mean |
|:-----------|---------:|--------:|-------:|
| Bengaluru  | 792.0000 | 76.0000 | 0.0960 |
| Chennai    | 300.0000 | 26.0000 | 0.0867 |
| Coimbatore | 131.0000 | 14.0000 | 0.1069 |
| Delhi      | 660.0000 | 60.0000 | 0.0909 |
| Hyderabad  | 531.0000 | 56.0000 | 0.1055 |
| Indore     | 169.0000 | 28.0000 | 0.1657 |
| Jaipur     | 348.0000 | 47.0000 | 0.1351 |
| Lucknow    | 169.0000 | 18.0000 | 0.1065 |
| Mumbai     | 628.0000 | 63.0000 | 0.1003 |
| Pune       | 272.0000 | 39.0000 | 0.1434 |

Highest observed rate for Indore (16.57%). Compare sample sizes before interpreting differences.

## payment_mode

| payment_mode     |      size |      sum |   mean |
|:-----------------|----------:|---------:|-------:|
| Card             |  743.0000 |  80.0000 | 0.1077 |
| Cash on Delivery |  694.0000 |  84.0000 | 0.1210 |
| UPI              | 2157.0000 | 217.0000 | 0.1006 |
| Wallet           |  406.0000 |  46.0000 | 0.1133 |

Highest observed rate for Cash on Delivery (12.10%). Compare sample sizes before interpreting differences.

## membership_level

| membership_level   |      size |      sum |   mean |
|:-------------------|----------:|---------:|-------:|
| Basic              |  677.0000 |  84.0000 | 0.1241 |
| Gold               | 2216.0000 | 220.0000 | 0.0993 |
| Silver             | 1107.0000 | 123.0000 | 0.1111 |

Highest observed rate for Basic (12.41%). Compare sample sizes before interpreting differences.

## delay band (min)

| delay band (min)   |      size |      sum |   mean |
|:-------------------|----------:|---------:|-------:|
| on time            |  465.0000 |  13.0000 | 0.0280 |
| 1-29               | 3190.0000 | 273.0000 | 0.0856 |
| 30-59              |  278.0000 |  81.0000 | 0.2914 |
| 60+                |   67.0000 |  60.0000 | 0.8955 |

Highest observed rate for 60+ (89.55%). Compare sample sizes before interpreting differences.

## Numerical summary

|                      |   count |   mean |    std |    min |    25% |    50% |    75% |     max |
|:---------------------|--------:|-------:|-------:|-------:|-------:|-------:|-------:|--------:|
| order_hour           | 4000.00 |  17.27 |   3.79 |  10.00 |  14.00 |  18.00 |  20.00 |   23.00 |
| items_count          | 4000.00 |   3.59 |   1.59 |   1.00 |   2.00 |   3.00 |   5.00 |    9.00 |
| order_value_inr      | 4000.00 | 396.19 | 365.63 |  95.00 | 245.00 | 311.00 | 429.00 | 8874.00 |
| delivery_distance_km | 4000.00 |   4.13 |   2.37 |   0.40 |   2.40 |   3.70 |   5.40 |   14.00 |
| promised_eta_min     | 4000.00 |  36.52 |   9.94 |  15.00 |  29.00 |  35.00 |  42.00 |   80.00 |
| actual_delivery_min  | 4000.00 |  50.93 |  18.76 |  13.00 |  39.00 |  49.00 |  59.00 |  290.00 |
| restaurant_rating    | 4000.00 |   4.08 |   0.48 |   2.50 |   3.80 |   4.10 |   4.40 |    5.00 |
| customer_age         | 4000.00 |  40.92 |  13.58 |  18.00 |  29.00 |  42.00 |  52.00 |   65.00 |
| customer_tenure_days | 4000.00 | 557.20 | 294.23 |   3.00 | 416.00 | 588.00 | 755.00 | 1309.00 |
| orders_last_90d      | 4000.00 |  10.91 |   5.79 |   1.00 |   5.00 |  13.00 |  15.00 |   22.00 |
| avg_order_value_inr  | 4000.00 | 370.37 | 183.70 | 156.00 | 262.00 | 299.00 | 355.00 |  963.00 |
| refund_requested     | 4000.00 |   0.11 |   0.31 |   0.00 |   0.00 |   0.00 |   0.00 |    1.00 |
| delay_min            | 4000.00 |  14.75 |  15.42 |   0.00 |   6.00 |  12.00 |  20.00 |  247.00 |

Median delay 12.0 min versus maximum 247 min. Long delays make the mean sensitive to extreme orders.
