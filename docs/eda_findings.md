# Exploratory analysis

## Raw observations

|                      |      min |       25% |       50% |       75% |        max |     skew |   outliers |
|:---------------------|---------:|----------:|----------:|----------:|-----------:|---------:|-----------:|
| order_value_inr      | 95.00000 | 244.75000 | 312.00000 | 430.00000 | 8874.00000 | 12.34201 |  421.00000 |
| delivery_distance_km |  0.40000 |   2.40000 |   3.70000 |   5.40000 |   14.00000 |  1.05935 |  106.00000 |
| actual_delivery_min  | 13.00000 |  39.00000 |  49.00000 |  59.00000 |  290.00000 |  2.62939 |  108.00000 |
| restaurant_rating    |  2.50000 |   3.70000 |   4.10000 |   4.40000 |    5.00000 | -0.13854 |   13.00000 |

order_value_inr has the largest absolute sample skewness.
The long positive tail pulls the mean above the median.
Outlier bounds are Q1 − 1.5 × IQR and Q3 + 1.5 × IQR. Missing cells are skipped.

### Pearson correlation with refund_requested

|                      |         r |
|:---------------------|----------:|
| refund_requested     |  1.000000 |
| actual_delivery_min  |  0.334324 |
| restaurant_rating    | -0.120365 |
| order_hour           |  0.076916 |
| items_count          |  0.051157 |
| orders_last_90d      | -0.033670 |
| avg_order_value_inr  |  0.033371 |
| delivery_distance_km |  0.019707 |
| promised_eta_min     |  0.017014 |
| customer_tenure_days | -0.015389 |
| customer_age         | -0.006183 |
| order_value_inr      |  0.000405 |

### city_tier

| city_tier   |     size |     sum |   rate % |
|:------------|---------:|--------:|---------:|
| Metro       | 3242.000 | 326.000 |   10.056 |
| Tier-2      |  838.000 | 110.000 |   13.126 |

### payment_mode

| payment_mode     |     size |     sum |   rate % |
|:-----------------|---------:|--------:|---------:|
| Card             |  758.000 |  83.000 |   10.950 |
| Cash on Delivery |  696.000 |  84.000 |   12.069 |
| UPI              | 2208.000 | 221.000 |   10.009 |
| Wallet           |  418.000 |  48.000 |   11.483 |

### weather

| weather   |     size |     sum |   rate % |
|:----------|---------:|--------:|---------:|
| Clear     | 3299.000 | 323.000 |    9.791 |
| Rain      |  781.000 | 113.000 |   14.469 |

### city

| city       |    size |    sum |   rate % |
|:-----------|--------:|-------:|---------:|
| Bengaluru  | 800.000 | 78.000 |    9.750 |
| Chennai    | 304.000 | 27.000 |    8.882 |
| Coimbatore | 133.000 | 14.000 |   10.526 |
| Delhi      | 673.000 | 60.000 |    8.915 |
| Hyderabad  | 537.000 | 56.000 |   10.428 |
| Indore     | 171.000 | 28.000 |   16.374 |
| Jaipur     | 359.000 | 50.000 |   13.928 |
| Lucknow    | 175.000 | 18.000 |   10.286 |
| Mumbai     | 655.000 | 66.000 |   10.076 |
| Pune       | 273.000 | 39.000 |   14.286 |

### membership_level

| membership_level   |     size |     sum |   rate % |
|:-------------------|---------:|--------:|---------:|
| Basic              |  686.000 |  85.000 |   12.391 |
| Gold               | 2261.000 | 226.000 |    9.996 |
| Silver             | 1133.000 | 125.000 |   11.033 |

## Clean unique orders

|                      |      min |       25% |       50% |       75% |        max |     skew |   outliers |
|:---------------------|---------:|----------:|----------:|----------:|-----------:|---------:|-----------:|
| order_value_inr      | 95.00000 | 245.00000 | 311.00000 | 429.00000 | 8874.00000 | 12.59388 |  410.00000 |
| delivery_distance_km |  0.40000 |   2.40000 |   3.70000 |   5.40000 |   14.00000 |  1.06488 |  105.00000 |
| actual_delivery_min  | 13.00000 |  39.00000 |  49.00000 |  59.00000 |  290.00000 |  2.59917 |  105.00000 |
| restaurant_rating    |  2.50000 |   3.80000 |   4.10000 |   4.40000 |    5.00000 | -0.14382 |   23.00000 |

order_value_inr has the largest absolute sample skewness.
The long positive tail pulls the mean above the median.
Outlier bounds are Q1 − 1.5 × IQR and Q3 + 1.5 × IQR. Missing cells are skipped.

### Pearson correlation with refund_requested

|                      |         r |
|:---------------------|----------:|
| refund_requested     |  1.000000 |
| actual_delivery_min  |  0.332252 |
| restaurant_rating    | -0.119980 |
| order_hour           |  0.078369 |
| items_count          |  0.050330 |
| avg_order_value_inr  |  0.036616 |
| orders_last_90d      | -0.036409 |
| customer_tenure_days | -0.017518 |
| delivery_distance_km |  0.016058 |
| promised_eta_min     |  0.014324 |
| customer_age         | -0.007160 |
| order_value_inr      |  0.003169 |

### city_tier

| city_tier   |     size |     sum |   rate % |
|:------------|---------:|--------:|---------:|
| Metro       | 3183.000 | 320.000 |   10.053 |
| Tier-2      |  817.000 | 107.000 |   13.097 |

### payment_mode

| payment_mode     |     size |     sum |   rate % |
|:-----------------|---------:|--------:|---------:|
| Card             |  743.000 |  80.000 |   10.767 |
| Cash on Delivery |  694.000 |  84.000 |   12.104 |
| UPI              | 2157.000 | 217.000 |   10.060 |
| Wallet           |  406.000 |  46.000 |   11.330 |

### weather

| weather   |     size |     sum |   rate % |
|:----------|---------:|--------:|---------:|
| Clear     | 3230.000 | 314.000 |    9.721 |
| Rain      |  770.000 | 113.000 |   14.675 |

### city

| city       |    size |    sum |   rate % |
|:-----------|--------:|-------:|---------:|
| Bengaluru  | 792.000 | 76.000 |    9.596 |
| Chennai    | 300.000 | 26.000 |    8.667 |
| Coimbatore | 131.000 | 14.000 |   10.687 |
| Delhi      | 660.000 | 60.000 |    9.091 |
| Hyderabad  | 531.000 | 56.000 |   10.546 |
| Indore     | 169.000 | 28.000 |   16.568 |
| Jaipur     | 348.000 | 47.000 |   13.506 |
| Lucknow    | 169.000 | 18.000 |   10.651 |
| Mumbai     | 628.000 | 63.000 |   10.032 |
| Pune       | 272.000 | 39.000 |   14.338 |

### membership_level

| membership_level   |     size |     sum |   rate % |
|:-------------------|---------:|--------:|---------:|
| Basic              |  677.000 |  84.000 |   12.408 |
| Gold               | 2216.000 | 220.000 |    9.928 |
| Silver             | 1107.000 | 123.000 |   11.111 |

### Delay at least 30 minutes

|       |      size |   mean |
|:------|----------:|-------:|
| False | 3655.0000 | 0.0782 |
| True  |  345.0000 | 0.4087 |

Late deliveries show a higher request rate. These group differences describe this simulation and do not prove causality.
