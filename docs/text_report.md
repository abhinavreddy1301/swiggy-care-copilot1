# Six-way ticket triage

| category              |   count |
|:----------------------|--------:|
| refund_status         |     150 |
| wrong_or_missing_item |     150 |
| payment_failure       |     150 |
| late_delivery         |     150 |
| app_or_account        |     150 |
| food_quality          |     150 |

Lowercase English words, discard URLs, tags, order IDs, punctuation and numbers.
Character TF-IDF (3–5) tolerates
word endings. Frozen MiniLM embeddings (weight 4) add paraphrase similarity. Logistic regression gives ranked scores for ambiguous complaints.

## Unseen primary templates

Of 48 primary patterns, hold out two per class (seed 2604), grouping by
normalized primary text after substituting dish names and stripping closing noise.
Train 667, test 233. Secondary distractor clauses can repeat.
Word plus character TF-IDF alone scored 0.2833 on this split. Adding MiniLM after seeing that result makes this an exploratory comparison. Hybrid accuracy 0.7940. Confusion rows are true, columns predicted.

```text
                       precision    recall  f1-score   support

        late_delivery     0.6154    0.8649    0.7191        37
wrong_or_missing_item     0.8462    0.6667    0.7458        33
      payment_failure     0.8636    0.8837    0.8736        43
        refund_status     0.9744    0.8837    0.9268        43
         food_quality     0.7400    0.9487    0.8315        39
       app_or_account     0.8182    0.4737    0.6000        38

             accuracy                         0.7940       233
            macro avg     0.8096    0.7869    0.7828       233
         weighted avg     0.8141    0.7940    0.7891       233

```

|                       |   late_delivery |   wrong_or_missing_item |   payment_failure |   refund_status |   food_quality |   app_or_account |
|:----------------------|----------------:|------------------------:|------------------:|----------------:|---------------:|-----------------:|
| late_delivery         |              32 |                       1 |                 2 |               1 |              0 |                1 |
| wrong_or_missing_item |               1 |                      22 |                 0 |               0 |              9 |                1 |
| payment_failure       |               2 |                       1 |                38 |               0 |              1 |                1 |
| refund_status         |               1 |                       0 |                 3 |              38 |              1 |                0 |
| food_quality          |               0 |                       1 |                 0 |               0 |             37 |                1 |
| app_or_account        |              16 |                       1 |                 1 |               0 |              2 |               18 |

## Deployment examples

After evaluation, refit the vectorizer and classifier on all tickets to cover
the small vocabulary. Scores below describe that artifact, not test accuracy.

|    | ticket                                                   | category              |   confidence |
|---:|:---------------------------------------------------------|:----------------------|-------------:|
|  0 | My food arrived 50 minutes late.                         | late_delivery         |      0.97323 |
|  1 | My app keeps crashing.                                   | app_or_account        |      0.99504 |
|  2 | One item is missing from my order.                       | wrong_or_missing_item |      0.99649 |
|  3 | My UPI payment was deducted but order was not confirmed. | payment_failure       |      0.99847 |
|  4 | Where is my refund?                                      | refund_status         |      0.9999  |
|  5 | Food was cold and the app crashed                        | food_quality          |      0.9945  |

Only one primary label is learned. Alternatives are uncalibrated and overlap can
mislead on unrelated inputs. Zero matched features returns unknown. Empty or
overlength tickets are rejected. Template data cannot measure real language coverage.
