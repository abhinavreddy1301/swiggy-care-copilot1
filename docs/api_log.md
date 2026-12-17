# API checks

Local FastAPI TestClient, isolated SQLite history.

## GET /

Expected 200 — Lists chat. Actual 200, passed.

Request

```json
null
```

Response

```json
{
  "project": "Swiggy Care Copilot",
  "endpoints": [
    "/",
    "/health",
    "/predict-refund",
    "/classify-ticket",
    "/retrieve-policy",
    "/chat"
  ]
}
```

## GET /health

Expected 200 — All models loaded. Actual 200, passed.

Request

```json
null
```

Response

```json
{
  "status": "ok",
  "refund_model": true,
  "ticket_model": true,
  "embedding_model": true,
  "policies": 12,
  "orders": 4000
}
```

## POST /predict-refund

Expected 200 — Valid probability. Actual 200, passed.

Request

```json
{
  "actual_delivery_min": 75,
  "promised_eta_min": 30,
  "order_hour": 20,
  "weather": "Rain",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "city_tier": "Metro",
  "orders_last_90d": 14,
  "customer_tenure_days": 450,
  "order_value_inr": 400,
  "avg_order_value_inr": 325,
  "delivery_distance_km": 3.2,
  "restaurant_rating": 4.2,
  "items_count": 3
}
```

Response

```json
{
  "probability": 0.3720688902,
  "risk": "High",
  "prediction": 1,
  "log_odds_factors": {
    "delay_min": 2.1866,
    "restaurant_rating": -0.1351,
    "large_basket": -0.1262,
    "rain": 0.1242
  }
}
```

## POST /classify-ticket

Expected 200 — App category. Actual 200, passed.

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
  "confidence": 0.99504,
  "alternatives": [
    {
      "category": "food_quality",
      "confidence": 0.00447
    },
    {
      "category": "wrong_or_missing_item",
      "confidence": 0.00024
    }
  ]
}
```

## POST /retrieve-policy

Expected 200 — Refund timeline. Actual 200, passed.

Request

```json
{
  "question": "How long does a card refund take?",
  "k": 1
}
```

Response

```json
[
  {
    "policy_id": "P02",
    "title": "Refund Timelines",
    "text": "Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
    "score": 0.710923
  }
]
```

## POST /chat

Expected 200 — Missing item citation. Actual 200, passed.

Request

```json
{
  "session_id": "demo",
  "message": "One item is missing from my order."
}
```

Response

```json
{
  "session_id": "demo",
  "response": "Ticket category: wrong_or_missing_item\n[P03] A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
  "detected_intent": [
    "ticket",
    "policy"
  ],
  "tool_results": [
    {
      "tool": "classify_ticket_tool",
      "result": {
        "category": "wrong_or_missing_item",
        "confidence": 0.99649,
        "alternatives": [
          {
            "category": "late_delivery",
            "confidence": 0.00266
          },
          {
            "category": "refund_status",
            "confidence": 0.00075
          }
        ]
      }
    },
    {
      "tool": "retrieve_policy_tool",
      "result": [
        {
          "policy_id": "P03",
          "title": "Missing or Wrong Items",
          "text": "A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
          "score": 0.555908
        },
        {
          "policy_id": "P05",
          "title": "Failed Payments with Amount Deducted",
          "text": "If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
          "score": 0.278905
        },
        {
          "policy_id": "P08",
          "title": "Promo Codes and Discounts",
          "text": "Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.",
          "score": 0.238077
        }
      ]
    },
    {
      "tool": "answer_policy_question_tool",
      "result": "[P03] A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers."
    }
  ],
  "citations": [
    "P03"
  ]
}
```

## POST /chat

Expected 404 — Unknown order. Actual 404, passed.

Request

```json
{
  "session_id": "demo",
  "message": "Risk of ORD999999?"
}
```

Response

```json
{
  "detail": "Unknown synthetic order ID"
}
```

## POST /classify-ticket

Expected 422 — Empty input rejected. Actual 422, passed.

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
