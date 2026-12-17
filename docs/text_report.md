# Ticket classification

| category              |   tickets |
|:----------------------|----------:|
| refund_status         |       150 |
| wrong_or_missing_item |       150 |
| payment_failure       |       150 |
| late_delivery         |       150 |
| app_or_account        |       150 |
| food_quality          |       150 |

| original                                                                              | clean                                                                             | stemmed                                            |
|:--------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------|:---------------------------------------------------|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed | promis refund come account disappoint              |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT                   | got paneer instead of chicken wrong item delivered this is urgent                 | got paneer instead chicken wrong item deliv urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT                     | card was charged and the app says payment pending this is urgent                  | card charg app say payment pend urgent             |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474       | incomplete order delivered the raita is absent                                    | incomplet order deliv raita absent                 |
| order delayed by almost an hour, nobody is updating me, thanks                        | order delayed by almost an hour nobody is updating me thanks                      | order delay hour updat thank                       |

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
