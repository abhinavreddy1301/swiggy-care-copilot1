# Data audit

## orders

Raw (4080, 21), exact duplicates removed 80, final (4000, 21).

|                      |   raw nulls |   final nulls | final type     |
|:---------------------|------------:|--------------:|:---------------|
| order_id             |           0 |             0 | object         |
| customer_id          |           0 |             0 | object         |
| order_date           |           0 |             0 | datetime64[ns] |
| order_hour           |           0 |             0 | int64          |
| city                 |           0 |             0 | object         |
| city_tier            |           0 |             0 | object         |
| cuisine_category     |           0 |             0 | object         |
| membership_level     |           0 |             0 | object         |
| payment_mode         |           0 |             0 | object         |
| weather              |           0 |             0 | object         |
| items_count          |           0 |             0 | int64          |
| order_value_inr      |           0 |             0 | int64          |
| delivery_distance_km |           0 |             0 | float64        |
| promised_eta_min     |           0 |             0 | int64          |
| actual_delivery_min  |           0 |             0 | int64          |
| restaurant_rating    |         169 |             0 | float64        |
| customer_age         |         195 |             0 | float64        |
| customer_tenure_days |           0 |             0 | int64          |
| orders_last_90d      |           0 |             0 | int64          |
| avg_order_value_inr  |           0 |             0 | int64          |
| refund_requested     |           0 |             0 | int64          |

## tickets

Raw (900, 4), exact duplicates removed 0, final (900, 4).

|             |   raw nulls |   final nulls | final type   |
|:------------|------------:|--------------:|:-------------|
| ticket_id   |           0 |             0 | object       |
| order_id    |           0 |             0 | object       |
| ticket_text |           0 |             0 | object       |
| category    |           0 |             0 | object       |

Dates parsed day first and exported in ISO format. Fixed synthetic defaults avoid
estimating statistics on holdout rows. Age uses the rounded midpoint (42, excluded
from prediction), rating the generator mean (4.1). Blank categories become Unknown.
Conflicting IDs, missing required fields, invalid numeric ranges and broken ticket
links fail preparation. No such failures remained.
Retained 8 values at or above INR 4500 (generator injection
boundary). These are valid stress cases. Log value reduces skew.
Ticket order links are randomly assigned and cannot label refund outcomes.
