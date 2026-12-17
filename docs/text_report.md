# Ticket classification

| category              |   tickets |
|:----------------------|----------:|
| refund_status         |       150 |
| wrong_or_missing_item |       150 |
| payment_failure       |       150 |
| late_delivery         |       150 |
| app_or_account        |       150 |
| food_quality          |       150 |

| original                                                                                                          | clean                                                                                                           | stemmed                                                                |
|:------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------|
| I was promised a refund but nothing has come back to my account, very disappointed!!!                             | i was promised a refund but nothing has come back to my account very disappointed                               | promis refund come account disappoint                                  |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT                                               | got paneer instead of chicken wrong item delivered this is urgent                                               | got paneer instead chicken wrong item deliv urgent                     |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT                                                 | card was charged and the app says payment pending this is urgent                                                | card charg app say payment pend urgent                                 |
| order delayed by almost an hour, nobody is updating me, thanks                                                    | order delayed by almost an hour nobody is updating me thanks                                                    | order delay hour updat thank                                           |
| MONEY GOT DEBITED FROM MY ACCOUNT BUT THE ORDER WAS NOT CONFIRMED, ALSO FOOD QUALITY WAS TERRIBLE, KINDLY RESOLVE | money got debited from my account but the order was not confirmed also food quality was terrible kindly resolve | money got debit account order confirm food qualiti terribl kind resolv |

Lowercase, strip URLs, handles, tags and order references, then keep alphabetic tokens.
Remove sklearn English stop words before Snowball stemming. Short stems merge
inflections cheaply without a dictionary. Examples versus contextual lemmas
are delivery → deliveri vs delivery, quality → qualiti vs quality,
charged → charg vs charge.

## Corpus exploration only

| matrix   |   vocabulary | shape      |   zero % |
|:---------|-------------:|:-----------|---------:|
| BoW      |          170 | (900, 170) | 96.12549 |
| TF-IDF   |          170 | (900, 170) | 96.12549 |

Manual example T0545 after preprocessing: promis refund come account disappoint.

TF(refund) = 1/5 = 0.20000000.
IDF = ln(900/129) = 1.94258236.
Product = 0.38851647. This manual definition uses no smoothing or L2 normalization.

|            |   manual score |
|:-----------|---------------:|
| come       |     0.71670379 |
| promis     |     0.56268214 |
| account    |     0.52254800 |
| disappoint |     0.50794298 |
| refund     |     0.38851647 |

## Shared stratified split

Seed 42. Fit TF-IDF on the 720 training tickets only, then logistic regression.
The second classifier uses lightly cleaned texts with 384-dimensional frozen
MiniLM vectors, Linear(384,32), ReLU, dropout 0.3 to discourage memorizing
template features and Linear(32,6). Adam learning rate 0.003, full batch,
integer targets with cross entropy on logits. Evaluation disables dropout and gradients.

|   epoch |   training loss |
|--------:|----------------:|
|      10 |        1.628206 |
|      20 |        1.331334 |
|      30 |        1.003756 |
|      40 |        0.717509 |
|      50 |        0.506695 |
|      60 |        0.372982 |
|      70 |        0.277953 |
|      80 |        0.236744 |
|      90 |        0.195369 |
|     100 |        0.177481 |

## TF-IDF

|                       |   precision |   recall |       F1 |   support |
|:----------------------|------------:|---------:|---------:|----------:|
| late_delivery         |    0.933333 | 0.933333 | 0.933333 | 30.000000 |
| wrong_or_missing_item |    0.878788 | 0.966667 | 0.920635 | 30.000000 |
| payment_failure       |    1.000000 | 0.933333 | 0.965517 | 30.000000 |
| refund_status         |    0.937500 | 1.000000 | 0.967742 | 30.000000 |
| food_quality          |    0.958333 | 0.766667 | 0.851852 | 30.000000 |
| app_or_account        |    0.878788 | 0.966667 | 0.920635 | 30.000000 |

Rows are true labels, columns predicted.

|                       |   late_delivery |   wrong_or_missing_item |   payment_failure |   refund_status |   food_quality |   app_or_account |
|:----------------------|----------------:|------------------------:|------------------:|----------------:|---------------:|-----------------:|
| late_delivery         |              28 |                       0 |                 0 |               0 |              1 |                1 |
| wrong_or_missing_item |               0 |                      29 |                 0 |               0 |              0 |                1 |
| payment_failure       |               1 |                       0 |                28 |               0 |              0 |                1 |
| refund_status         |               0 |                       0 |                 0 |              30 |              0 |                0 |
| food_quality          |               1 |                       3 |                 0 |               2 |             23 |                1 |
| app_or_account        |               0 |                       1 |                 0 |               0 |              0 |               29 |

## MLP

|                       |   precision |   recall |       F1 |   support |
|:----------------------|------------:|---------:|---------:|----------:|
| late_delivery         |    0.967742 | 1.000000 | 0.983607 | 30.000000 |
| wrong_or_missing_item |    0.966667 | 0.966667 | 0.966667 | 30.000000 |
| payment_failure       |    1.000000 | 1.000000 | 1.000000 | 30.000000 |
| refund_status         |    0.966667 | 0.966667 | 0.966667 | 30.000000 |
| food_quality          |    1.000000 | 0.866667 | 0.928571 | 30.000000 |
| app_or_account        |    0.909091 | 1.000000 | 0.952381 | 30.000000 |

Rows are true labels, columns predicted.

|                       |   late_delivery |   wrong_or_missing_item |   payment_failure |   refund_status |   food_quality |   app_or_account |
|:----------------------|----------------:|------------------------:|------------------:|----------------:|---------------:|-----------------:|
| late_delivery         |              30 |                       0 |                 0 |               0 |              0 |                0 |
| wrong_or_missing_item |               0 |                      29 |                 0 |               0 |              0 |                1 |
| payment_failure       |               0 |                       0 |                30 |               0 |              0 |                0 |
| refund_status         |               1 |                       0 |                 0 |              29 |              0 |                0 |
| food_quality          |               0 |                       1 |                 0 |               1 |             26 |                2 |
| app_or_account        |               0 |                       0 |                 0 |               0 |              0 |               30 |

## F1 and errors

|                       |   TF-IDF |      MLP |
|:----------------------|---------:|---------:|
| late_delivery         | 0.933333 | 0.983607 |
| wrong_or_missing_item | 0.920635 | 0.966667 |
| payment_failure       | 0.965517 | 1.000000 |
| refund_status         | 0.967742 | 0.966667 |
| food_quality          | 0.851852 | 0.928571 |
| app_or_account        | 0.920635 | 0.952381 |
| macro                 | 0.926619 | 0.966315 |

Training loss moves from 1.62821 to 0.17748, indicating the network learns the training patterns.
MLP training macro-F1 0.975003 versus test 0.966315 gives a gap of 0.008688, but repeated templates may conceal overfitting to wording.

Route with MLP for highest macro-F1, preferring cheaper TF-IDF on ties.
This required choice uses test scores and can overstate future performance.
Distinct errors without embedded URLs follow, starting with the stronger classifier.

| ticket                                                                                                                                      | model   | true                  | prediction            | likely cause                     |
|:--------------------------------------------------------------------------------------------------------------------------------------------|:--------|:----------------------|:----------------------|:---------------------------------|
| how many more days will the refund take to reflect, also why is my dinner so delayed, please help order #ORD003456                          | MLP     | refund_status         | late_delivery         | Secondary complaint may dominate |
| My raita was not in the package at all, also unable to update my delivery address in the application, please help!!!                        | MLP     | wrong_or_missing_item | app_or_account        | Secondary complaint may dominate |
| The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!! | MLP     | food_quality          | refund_status         | Secondary complaint may dominate |
| The fried rice was spilled everywhere and the packing was leaking, also the app keeps freezing on the payment page, this is urgent!!!       | MLP     | food_quality          | app_or_account        | Secondary complaint may dominate |
| The paneer tikka was spilled everywhere and the packing was leaking, also the app keeps freezing on the payment page, please help!!!        | MLP     | food_quality          | app_or_account        | Secondary complaint may dominate |
| The wallet payment did not go through yet money is gone, also food still has not reached me after waiting so long!!!                        | TF-IDF  | payment_failure       | late_delivery         | Secondary complaint may dominate |
| cannot log in, the otp never arrives on my phone, also they packed the wrong item and forgot the extra side, thanks                         | TF-IDF  | app_or_account        | wrong_or_missing_item | Secondary complaint may dominate |
| the food was cold and tasted stale when it arrived, also refund shows processed but I have not received it in my bank                       | TF-IDF  | food_quality          | refund_status         | Secondary complaint may dominate |
| payment failed twice and the amount was still deducted, also my account got locked after a password reset attempt, kindly resolve           | TF-IDF  | payment_failure       | app_or_account        | Secondary complaint may dominate |
| the masala dosa was spilled everywhere and the packing was leaking, also the item I paid for is missing in the delivery order #ORD001101    | TF-IDF  | food_quality          | wrong_or_missing_item | Secondary complaint may dominate |
| THE COLD COFFEE WAS SPILLED EVERYWHERE AND THE PACKING WAS LEAKING, ALSO MY ITEM WAS NOT IN THE PACKAGE AT ALL                              | TF-IDF  | food_quality          | wrong_or_missing_item | Secondary complaint may dominate |
| order delayed by almost an hour, nobody is updating me, also the app keeps freezing on the payment page                                     | TF-IDF  | late_delivery         | app_or_account        | Secondary complaint may dominate |
| rider keeps circling and my order has not arrived yet, also portion size was tiny and the taste was awful                                   | TF-IDF  | late_delivery         | food_quality          | Secondary complaint may dominate |
| FOUND A HAIR IN MY BUTTER NAAN, THIS IS UNHYGIENIC, ALSO THE APP CRASHES EVERY TIME I OPEN THE CART                                         | TF-IDF  | food_quality          | app_or_account        | Secondary complaint may dominate |
