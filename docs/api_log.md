# Local API evidence

Run in separate terminals from the repository root in the active environment.

```text
python -m uvicorn app:app --host 127.0.0.1 --port 8765
python -m src.benchmark
```

Elapsed times include client and loopback overhead on this machine.

GET /health returned 200

```json
{"model_version": "v2", "status": "ok", "refund_model": true, "ticket_model": true, "embedding_model": true, "policies": 12, "orders": 4000}
```

## POST /predict-risk · expected 200, actual 200 · 20.753 ms

Request

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```

Response

```json
{
  "probability": 0.2631959830569635,
  "threshold": 0.2,
  "flag": true
}
```

## POST /predict-risk · expected 200, actual 200 · 9.555 ms

Request

```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_high_value_order": false
}
```

Response

```json
{
  "probability": 0.039105150166278406,
  "threshold": 0.2,
  "flag": false
}
```

## POST /predict-risk · expected 422, actual 422 · 1.069 ms

Request

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 0,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```

Response

```json
{
  "detail": [
    {
      "type": "greater_than",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Input should be greater than 0",
      "input": 0,
      "ctx": {
        "gt": 0
      }
    }
  ]
}
```

## POST /triage · expected 200, actual 200 · 40.741 ms

Request

```json
{
  "ticket_text": "My app keeps crashing."
}
```

Response

```json
{
  "category": "app_or_account",
  "confidence": 0.9684670567512512
}
```

## POST /triage · expected 200, actual 200 · 12.616 ms

Request

```json
{
  "ticket_text": "My UPI payment was deducted but order was not confirmed."
}
```

Response

```json
{
  "category": "payment_failure",
  "confidence": 0.9747977256774902
}
```

## POST /triage · expected 422, actual 422 · 1.328 ms

Request

```json
{
  "ticket_text": " "
}
```

Response

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "ticket_text"
      ],
      "msg": "String should have at least 1 character",
      "input": " ",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

## POST /ask · expected 200, actual 200 · 31.547 ms

Request

```json
{
  "message": "My order ORD000266 was very late.",
  "session_id": "demo"
}
```

Response

```json
{
  "session_id": "demo",
  "answer": "ORD000266 has a delay of 104 minutes. P01 wallet compensation is INR 100. [P01]",
  "trace": [
    {
      "thought": "Validate the order before using it",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "order_value_inr": 406,
        "membership_level": "Gold",
        "delay_min": 104
      }
    },
    {
      "thought": "Check the P01 delivery thresholds",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "delay_min": 104,
        "amount_inr": 100,
        "policy_id": "P01"
      }
    },
    {
      "thought": "Search the handbook for relevant guidance",
      "action": "search_policy",
      "action_input": "My order ORD000266 was very late. late delivery compensation",
      "observation": {
        "results": [
          {
            "chunk_id": "P01",
            "policy_id": "P01",
            "title": "Late Delivery Compensation",
            "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.",
            "start": 24,
            "end": 329,
            "policies": [
              "P01"
            ],
            "score": 0.613111827481639
          },
          {
            "chunk_id": "P03",
            "policy_id": "P03",
            "title": "Missing or Wrong Items",
            "text": "## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
            "start": 607,
            "end": 835,
            "policies": [
              "P03"
            ],
            "score": 0.5391649627423998
          },
          {
            "chunk_id": "P05",
            "policy_id": "P05",
            "title": "Failed Payments with Amount Deducted",
            "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
            "start": 1095,
            "end": 1363,
            "policies": [
              "P05"
            ],
            "score": 0.45358159679550036
          }
        ]
      }
    }
  ]
}
```

## POST /ask · expected 200, actual 200 · 38.737 ms

Request

```json
{
  "message": "Will I get any compensation for it?",
  "session_id": "demo"
}
```

Response

```json
{
  "session_id": "demo",
  "answer": "ORD000266 has a delay of 104 minutes. P01 wallet compensation is INR 100. [P01]",
  "trace": [
    {
      "thought": "Validate the order before using it",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "order_value_inr": 406,
        "membership_level": "Gold",
        "delay_min": 104
      }
    },
    {
      "thought": "Check the P01 delivery thresholds",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "delay_min": 104,
        "amount_inr": 100,
        "policy_id": "P01"
      }
    },
    {
      "thought": "Search the handbook for relevant guidance",
      "action": "search_policy",
      "action_input": "Will I get any compensation for it? late delivery compensation",
      "observation": {
        "results": [
          {
            "chunk_id": "P01",
            "policy_id": "P01",
            "title": "Late Delivery Compensation",
            "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.",
            "start": 24,
            "end": 329,
            "policies": [
              "P01"
            ],
            "score": 0.5764239228539375
          },
          {
            "chunk_id": "P03",
            "policy_id": "P03",
            "title": "Missing or Wrong Items",
            "text": "## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
            "start": 607,
            "end": 835,
            "policies": [
              "P03"
            ],
            "score": 0.4478012816795482
          },
          {
            "chunk_id": "P05",
            "policy_id": "P05",
            "title": "Failed Payments with Amount Deducted",
            "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
            "start": 1095,
            "end": 1363,
            "policies": [
              "P05"
            ],
            "score": 0.34305900182594257
          }
        ]
      }
    }
  ]
}
```

## POST /ask · expected 422, actual 422 · 1.481 ms

Request

```json
{
  "message": "Where is ORD00026?",
  "session_id": "demo"
}
```

Response

```json
{
  "detail": {
    "answer": "Please supply one valid ID like ORD000123.",
    "trace": [],
    "error": "Please supply one valid ID like ORD000123."
  }
}
```

## Warm in-process benchmark

| Mode | Orders | Total ms | Mean ms/order |
|---|---:|---:|---:|
| predict_one | 100 | 817.7026 | 8.177026 |
| predict_batch including CSV I/O | 4000 | 44.9693 | 0.011242 |

Maximum in-memory probability difference across the first 100 orders was 2.220e-16.

- Live support needs one immediate risk estimate for an active conversation.
- Individual scoring avoids waiting to fill a batch.
- Use batch mode to prepare a nightly review queue of delivered orders.
- Vectorized features and one model call amortize overhead across the file.
