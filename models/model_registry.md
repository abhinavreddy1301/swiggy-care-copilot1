# Refund models

| file         | data                            | model    | parameters                                                              |   test AUC |   F1 at 0.5 | training date   |
|:-------------|:--------------------------------|:---------|:------------------------------------------------------------------------|-----------:|------------:|:----------------|
| model_v1.pkl | data/processed/orders_model.csv | Logistic | {'logisticregression__C': 1, 'logisticregression__solver': 'liblinear'} |   0.795886 |    0.358491 | 2026-12-17      |
| model_v2.pkl | data/processed/orders_model.csv | Logistic | {'logisticregression__C': 1, 'logisticregression__solver': 'liblinear'} |   0.795886 |    0.358491 | 2026-12-17      |

Both selected by training CV AUC. v1 covers untuned candidates and v2 includes searches. They can coincide. Serving uses v2 at 0.2.
