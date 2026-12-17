# Care agent

## Routing rules

Perceive raw text, ID and predicted class. Apply validation and routing rules,
execute tools, then render the first tagged source with the deterministic mock.
Trace entries include thought (rule label), action, action_input and observation.

| Condition | Operation |
|---|---|
| Blank, malformed or multiple IDs | Refuse without tools |
| Explicit ID or remembered ID for delay, compensation or risk | get_order_details first, stop if unknown |
| Confirmed ID, any class | check_delay_compensation using actual minus promised, P01 |
| Risk request with known order | predict_refund_risk with model v2 |
| Earlier question or identity query | Put vector recall or facts first as MEMORY |
| Policy question or complaint | search_policy, enrich delays and confident declarative complaints with topic cues |
| Other message without an order | Search with the same minimum similarity gate |

## Single session

The prompt includes key facts, recent role/text messages and two similar earlier
turns. Tokens count whitespace-separated message words before adding the current turn.
Turn 3 uses the stored order to call P01. Turn 11 reads facts outside the
truncated buffer. Turn 12 uses the vector match to turn 6.

|    | user                                                          | answer                                                                                                                                                                                                                                                                                     | tools                                                      | source        |   tokens | dropped   | recalled (score)            |
|---:|:--------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------|:--------------|---------:|:----------|:----------------------------|
|  1 | Hi, I am Aarav from Pune.                                     | Name Aarav, city Pune, last order unknown. [MEMORY]                                                                                                                                                                                                                                        | none                                                       | key facts     |        0 | False     |                             |
|  2 | My order ORD000266 was very late.                             | ORD000266 has a delay of 104 minutes. P01 wallet compensation is INR 100. [P01]                                                                                                                                                                                                            | get_order_details, check_delay_compensation, search_policy | tools         |       14 | False     | 1 (0.152351)                |
|  3 | Will I get any compensation for it?                           | ORD000266 has a delay of 104 minutes. P01 wallet compensation is INR 100. [P01]                                                                                                                                                                                                            | get_order_details, check_delay_compensation, search_policy | tools         |       34 | False     | 2 (0.113161), 1 (0.045136)  |
|  4 | Also what is the refund timeline for UPI?                     | ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | search_policy                                              | tools         |       55 | False     | 2 (0.270697), 3 (0.217788)  |
|  5 | Can I use two promo codes next time?                          | ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]                                                                        | search_policy                                              | tools         |      113 | False     | 2 (0.239860), 3 (0.153262)  |
|  6 | How do I change my registered mobile number?                  | ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]   | search_policy                                              | tools         |      149 | True      | 5 (0.220298), 2 (0.134728)  |
|  7 | Do Gold members get free delivery?                            | ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]                                                                       | search_policy                                              | tools         |      150 | True      | 2 (0.192119), 3 (0.187873)  |
|  8 | The app freezes on the cart page.                             | ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]                                                        | search_policy                                              | tools         |      136 | True      | 2 (0.188172), 7 (0.129605)  |
|  9 | What is the cancellation fee after the restaurant accepts?    | ## P07 - Order Cancellation An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]                 | search_policy                                              | tools         |      140 | True      | 4 (0.324125), 7 (0.306508)  |
| 10 | Is Cash on Delivery allowed for a 2500 rupee order?           | ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]                                                                        | search_policy                                              | tools         |      147 | True      | 7 (0.419972), 9 (0.230250)  |
| 11 | Remind me which order I complained about and what is my name? | Name Aarav, city Pune, last order ORD000266. [MEMORY]                                                                                                                                                                                                                                      | none                                                       | key facts     |      144 | True      | 2 (0.492157), 3 (0.188000)  |
| 12 | What did I ask earlier about changing my number?              | Turn 6 (similarity 0.555209): How do I change my registered mobile number? [MEMORY]                                                                                                                                                                                                        | none                                                       | vector memory |      125 | True      | 6 (0.555209), 11 (0.305899) |

## Fresh sessions

| message                                         | tools                                                      | INR   | answer                                                                                                                                                                                                                                                                                     | matches   |
|:------------------------------------------------|:-----------------------------------------------------------|:------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------|
| ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation, search_policy | 100   | ORD000266 has a delay of 104 minutes. P01 wallet compensation is INR 100. [P01]                                                                                                                                                                                                            | True      |
| Order ORD000047 arrived late                    | get_order_details, check_delay_compensation, search_policy | 50    | ORD000047 has a delay of 58 minutes. P01 wallet compensation is INR 50. [P01]                                                                                                                                                                                                              | True      |
| ORD000009 reached after a long wait             | get_order_details, check_delay_compensation, search_policy | 50    | ORD000009 has a delay of 30 minutes. P01 wallet compensation is INR 50. [P01]                                                                                                                                                                                                              | True      |
| ORD000001 was a bit late                        | get_order_details, check_delay_compensation, search_policy | 0     | ORD000001 has a delay of 29 minutes. P01 wallet compensation is INR 0. [P01]                                                                                                                                                                                                               | True      |
| ORD000002 was fine, just checking the status    | get_order_details, check_delay_compensation                | 0     | ORD000002 has a delay of 8 minutes. P01 wallet compensation is INR 0. [P01]                                                                                                                                                                                                                | True      |
| ORD999999 never reached me                      | get_order_details                                          | N/A   | Sorry, order not found. Please check the order ID.                                                                                                                                                                                                                                         | True      |
| Where is ORD00026?                              | none                                                       | N/A   | Please supply one valid ID like ORD000123.                                                                                                                                                                                                                                                 | True      |
| How long does a card refund take?               | search_policy                                              | N/A   | ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | True      |

## Refusals

| input       | actions               | reply                                              |
|:------------|:----------------------|:---------------------------------------------------|
| 'ORD00026'  | []                    | Please supply one valid ID like ORD000123.         |
| '   '       | []                    | Please send a message of 1 to 5000 characters.     |
| 'ORD999999' | ['get_order_details'] | Sorry, order not found. Please check the order ID. |

## Single agent or several

- One router can execute all four local tools with low overhead.
- A shared session keeps order references consistent.
- A single trace makes refusal order easy to audit.
- Splitting would add handoffs and duplicate state for this small workflow.
- Separate agents would help if policy and risk needed distinct access controls.
- A triage agent would pass category and validated ID to the risk agent.
- Policy search would receive only a redacted question and return cited evidence.
- A coordinator would merge the risk flag and evidence for human review.
