# Policy retrieval

12 sections preserve IDs and conditions. 15 sequential
200-character slices can disconnect headings, amounts and exceptions.
Examples of broken boundaries follow (escaped newlines).

```text
F01 '# Care Policy Handbook\n\n## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or'
F02 ' more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.\n\n## P02 - Refund Timelines\nApproved refunds go back to the original paym'
F03 'ent method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was pl'
```

MiniLM all-MiniLM-L6-v2 encodes both sets into 384 columns. Store sections
in data/processed/policies.json. Maximum absolute difference from sklearn
across 144 cosine pairs was 1.998e-15.

## Retrieval

Fixed hits require any character overlap with the expected section.
Keyword scores count distinct non-stopword matches, ties in handbook order.
Each row gives the top result and vocabulary cues for interpreting misses.
F08 misses Gold because payment wording attracts the search to cash rules.
The unresolved issue lacks an explicit escalation cue and is mistaken for an item complaint.
Fixed slice coverage (overlap IDs) follows.

| slice   | policies   |
|:--------|:-----------|
| F01     | P01        |
| F02     | P01, P02   |
| F03     | P02        |
| F04     | P02, P03   |
| F05     | P03, P04   |
| F06     | P04, P05   |
| F07     | P05, P06   |
| F08     | P06, P07   |
| F09     | P07        |
| F10     | P07, P08   |
| F11     | P08, P09   |
| F12     | P09, P10   |
| F13     | P10, P11   |
| F14     | P11, P12   |
| F15     | P12        |

| query                                                                 | gold   | section   | fixed   | keyword   | wording gap                                  |
|:----------------------------------------------------------------------|:-------|:----------|:--------|:----------|:---------------------------------------------|
| My food reached after an hour, do I get anything for the wait?        | P01    | P04       | F05     | P04       | wait vs delay, food distracts toward quality |
| How long until the money is back in my bank account after cancelling? | P02    | P02       | F03     | P05       | bank money back vs approved refunds          |
| They forgot to include my raita                                       | P03    | P03       | F04     | P01       | forgot raita vs missing item                 |
| The biryani was stone cold and soggy when it arrived                  | P04    | P04       | F05     | P04       | soggy biryani vs food quality                |
| Amount debited from my UPI but the order did not go through           | P05    | P05       | F06     | P02       | debited vs deducted                          |
| Can I pay by cash for a 3000 rupee order?                             | P06    | P06       | F08     | P01       | rupees vs INR                                |
| I changed my mind right after placing the order, any charge?          | P07    | P07       | F09     | P07       | changed mind vs cancellation                 |
| Can I use two coupons together?                                       | P08    | P08       | F10     | P01       | coupons vs promo codes                       |
| I got a new SIM and need to update my registered number               | P09    | P09       | F11     | P09       | SIM vs mobile                                |
| The app freezes whenever I open the cart                              | P10    | P10       | F13     | P10       | freezes vs freezing                          |
| Do Gold members pay delivery fee on small orders?                     | P11    | P11       | F08     | P11       | small orders vs minimum spend                |
| Nobody solved my issue for three days, who do I talk to?              | P12    | P03       | F15     | P02       | unsolved issue vs escalation                 |

|         | hit@1          | hit@3          |
|:--------|:---------------|:---------------|
| Section | 10/12 (83.33%) | 11/12 (91.67%) |
| Fixed   | 10/12 (83.33%) | 11/12 (91.67%) |
| Keyword | 5/12 (41.67%)  | 8/12 (66.67%)  |

## Grounding

MIN_SCORE = 0.25. The highest outside score was 0.138075
and the lowest in-scope score was 0.276282.
A cutoff in the gap rejects these controls. The sample is small and this
choice cannot guarantee correct refusal for other topics.
Correct citations 10/12.
Wrongly refused 0/12.
Correct refusals 3/3.

| query                                                                 | gold   |    score | mock response                                                                                                                                                                                                                                                                              | correct   |
|:----------------------------------------------------------------------|:-------|---------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------|
| My food reached after an hour, do I get anything for the wait?        | P01    | 0.445999 | ## P04 - Food Quality Complaints Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]                   | False     |
| How long until the money is back in my bank account after cancelling? | P02    | 0.533959 | ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | True      |
| They forgot to include my raita                                       | P03    | 0.307988 | ## P03 - Missing or Wrong Items A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03]                                                   | True      |
| The biryani was stone cold and soggy when it arrived                  | P04    | 0.276282 | ## P04 - Food Quality Complaints Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]                   | True      |
| Amount debited from my UPI but the order did not go through           | P05    | 0.519016 | ## P05 - Failed Payments with Amount Deducted If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference. [P05]           | True      |
| Can I pay by cash for a 3000 rupee order?                             | P06    | 0.550656 | ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]                                                                        | True      |
| I changed my mind right after placing the order, any charge?          | P07    | 0.408788 | ## P07 - Order Cancellation An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]                 | True      |
| Can I use two coupons together?                                       | P08    | 0.424650 | ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]                                                                        | True      |
| I got a new SIM and need to update my registered number               | P09    | 0.490538 | ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]   | True      |
| The app freezes whenever I open the cart                              | P10    | 0.530621 | ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]                                                        | True      |
| Do Gold members pay delivery fee on small orders?                     | P11    | 0.662287 | ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]                                                                       | True      |
| Nobody solved my issue for three days, who do I talk to?              | P12    | 0.332236 | ## P03 - Missing or Wrong Items A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03]                                                   | False     |
| What is the capital of Australia?                                     |        | 0.020693 | No policy found for this question.                                                                                                                                                                                                                                                         | True      |
| Recommend a good laptop under 60000 rupees                            |        | 0.138075 | No policy found for this question.                                                                                                                                                                                                                                                         | True      |
| How do I invest in mutual funds?                                      |        | 0.046191 | No policy found for this question.                                                                                                                                                                                                                                                         | True      |

## Retrieval versus fine-tuning

- The delivery thresholds of 30 and 60 minutes may change.
- Update the authoritative text and rebuild the index when they change.
- Review the compensation tool against the revised thresholds as well.
- Each quote has a source that an auditor can check directly.
- Retraining on every policy edit would be slower and risks stale facts.
- Retrieval can still confuse a wait with food quality or miss implicit escalation.
- For refund likelihood, a classifier can learn patterns from labelled orders.
- A policy paragraph alone cannot estimate those probabilities.
