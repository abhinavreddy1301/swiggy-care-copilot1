# Tool coordination

A deterministic Python router separates clauses and checks risk terms before
distinguishing questions from complaints. predict_refund_risk_tool looks up a
clean order and scores it. classify_ticket_tool ranks complaint labels.
retrieve_policy_tool finds evidence and answer_policy_question_tool quotes it.
No tool can change an order, check a real account or issue a refund.

SQLite records question, reply, categories, last order and citations per session.
An order ID carries forward for risk follow-ups and P02 supports a payment-method
follow-up. Use memory.history and memory.clear to read or remove a session.
Only basic email and long number redaction is applied. Use synthetic messages
and unique session IDs. No authentication, encryption or automatic expiry.
Clause splitting is heuristic and can separate related phrases. Single-order
queries only. Status questions can receive only general handbook guidance.

## Recorded session

**Customer** Is order ORD000123 likely to get a refund?

ORD000123 has low predicted request risk (3.3%). This does not determine approval.

**Customer** My food arrived 50 minutes late.

Ticket category: late_delivery

[P01] When an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.

**Customer** My UPI payment was deducted but order was not confirmed.

Ticket category: payment_failure

[P05] If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.

**Customer** Where is my refund?

Ticket category: refund_status

I cannot check individual refund status.

[P02] Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.

**Customer** How long does a card refund take?

[P02] Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.

**Customer** What about UPI?

[P02] Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.

**Customer** One item is missing from my order and my app keeps crashing.

Ticket category: wrong_or_missing_item

[P03] A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.

Ticket category: app_or_account

[P10] For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.
