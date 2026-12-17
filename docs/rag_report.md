# Local handbook retrieval

One heading per chunk preserves all exceptions. Embed title plus body using
sentence-transformers/all-MiniLM-L6-v2 (384 dimensions, packaged safetensors).
Cache in memory. Rank by exact cosine via dot product on unit vectors. Scores
are similarities, not probabilities. Quote the first verified chunk in the top
three with a matching topic and cosine at least 0.32. This heuristic can miss
paraphrases or retrieve related but incomplete rules. No personal lookup.
The prompt builder exposes the evidence for inspection. The deterministic
renderer enforces the citation and abstention rules directly.

## My food arrived 50 minutes late.

P04 (0.484), P03 (0.398), P01 (0.371)

[P01] When an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.

## How long does a card refund take?

P02 (0.711), P05 (0.414), P01 (0.400)

[P02] Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.

## One item is missing from my order.

P03 (0.540), P08 (0.281), P05 (0.237)

[P03] A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.

## My food was stale.

P04 (0.446), P03 (0.189), P12 (0.177)

[P04] Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review.

## My UPI payment was deducted but order was not confirmed.

P05 (0.527), P02 (0.411), P01 (0.397)

[P05] If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.

## Can I pay cash on delivery?

P06 (0.788), P08 (0.366), P01 (0.334)

[P06] Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.

## Can I cancel my order?

P07 (0.691), P05 (0.439), P08 (0.387)

[P07] An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.

## Can I combine promo codes?

P08 (0.719), P06 (0.244), P01 (0.205)

[P08] Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.

## How do I change my mobile number?

P09 (0.644), P10 (0.152), P07 (0.076)

[P09] The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.

## My app keeps crashing.

P10 (0.673), P04 (0.067), P12 (0.033)

[P10] For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.

## What are Gold membership benefits?

P11 (0.727), P08 (0.128), P01 (0.125)

[P11] Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days.

## How is an unresolved ticket escalated?

P12 (0.730), P03 (0.248), P05 (0.227)

[P12] A ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.

## Can I book a flight?

P06 (0.242), P12 (0.190), P08 (0.189)

Sorry, the handbook has insufficient evidence to answer that question.
