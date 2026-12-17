# Model registry · seed 2604

- refund.joblib stores the fitted Logistic pipeline and alert threshold 0.18.
  Input schema in src.features, output probability of refund_requested=1.
  See evaluation.csv and importance.csv. Rebuild with python -m src.train.
- segments.joblib stores standardized customer KMeans on src.segments.PROFILE.
- tickets.joblib stores character TF-IDF, MiniLM transform and six-way logistic regression. Rebuild with python -m src.text.
