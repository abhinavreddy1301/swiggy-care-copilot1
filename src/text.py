"""Local ticket triage with character TF-IDF."""

import re
from functools import cache

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.preprocessing import FunctionTransformer

from src.data import CLEAN, DOC, LABELS, MODELS, SEED
from src.encoder import embed

MAX_LENGTH = 5000


def normalize(text):
    if not isinstance(text, str) or len(text) > MAX_LENGTH:
        raise ValueError("Ticket must be a string of at most 5000 characters")
    text = re.sub(r"https?://\S+|(?:order\s*)?#?ord\d+|@\w+|#\w+", " ", text.lower())
    words = " ".join(re.findall("[a-z]+", text))
    if not words:
        raise ValueError("Ticket needs readable words")
    return words


def template(text):
    """Group by primary pattern, ignoring inserted numbers, dishes and closing noise."""
    first = re.split(
        r", (?:also |thanks|please help|this is urgent|very disappointed|need a quick solution|kindly resolve)",
        text.lower(),
    )[0]
    return re.sub(
        r"raita|butter naan|veg biryani|masala dosa|gulab jamun|fried rice|paneer tikka|cold coffee",
        "dish",
        normalize(first),
    )


@cache
def ticket_model():
    return joblib.load(MODELS / "tickets.joblib")


def classify_ticket(ticket_text):
    text = normalize(ticket_text)
    model = ticket_model()
    features = model[0].transform([text])
    if features[:, :-384].nnz == 0:
        return {"category": "unknown", "confidence": 0.0, "alternatives": []}
    scores = model[1].predict_proba(features)[0]
    ranking = scores.argsort()[::-1][:3]

    def result(i):
        return {
            "category": str(model.classes_[i]),
            "confidence": round(float(scores[i]), 5),
        }

    return {**result(ranking[0]), "alternatives": [result(i) for i in ranking[1:]]}


def train():
    data = pd.read_csv(CLEAN / "tickets.csv")
    groups = data.ticket_text.map(template)
    unique = pd.DataFrame({"group": groups, "label": data.category}).drop_duplicates()
    held = unique.groupby("label").sample(n=2, random_state=SEED)
    test = groups.isin(held.group)
    x = data.ticket_text.map(normalize)
    y = data.category
    lexical = make_pipeline(
        FeatureUnion(
            [
                ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
                (
                    "char",
                    TfidfVectorizer(
                        analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True
                    ),
                ),
            ]
        ),
        LogisticRegression(C=5, random_state=SEED, max_iter=500),
    )
    baseline = lexical.fit(x[~test], y[~test]).score(x[test], y[test])
    model = make_pipeline(
        FeatureUnion(
            [
                (
                    "char",
                    TfidfVectorizer(
                        analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True
                    ),
                ),
                ("semantic", FunctionTransformer(embed)),
            ],
            transformer_weights={"semantic": 4},
        ),
        LogisticRegression(C=5, random_state=SEED, max_iter=500),
    )
    model.fit(x[~test], y[~test])
    pred = model.predict(x[test])
    report = classification_report(
        y[test], pred, labels=LABELS, zero_division=0, digits=4
    )
    matrix = pd.DataFrame(
        confusion_matrix(y[test], pred, labels=LABELS), index=LABELS, columns=LABELS
    )
    accuracy = accuracy_score(y[test], pred)
    print(report)
    # Refit the deployment artifact after measuring generalization.
    model.fit(x, y)
    joblib.dump(model, MODELS / "tickets.joblib", compress=3)
    ticket_model.cache_clear()
    examples = [
        "My food arrived 50 minutes late.",
        "My app keeps crashing.",
        "One item is missing from my order.",
        "My UPI payment was deducted but order was not confirmed.",
        "Where is my refund?",
        "Food was cold and the app crashed",
    ]
    table = pd.DataFrame([{"ticket": q, **classify_ticket(q)} for q in examples]).drop(
        columns="alternatives"
    )
    doc = f"""# Six-way ticket triage

{y.value_counts().to_frame("count").to_markdown()}

Lowercase English words, discard URLs, tags, order IDs, punctuation and numbers.
Character TF-IDF (3–5) tolerates
word endings. Frozen MiniLM embeddings (weight 4) add paraphrase similarity. Logistic regression gives ranked scores for ambiguous complaints.

## Unseen primary templates

Of {len(unique)} primary patterns, hold out two per class (seed {SEED}), grouping by
normalized primary text after substituting dish names and stripping closing noise.
Train {sum(~test)}, test {sum(test)}. Secondary distractor clauses can repeat.
Word plus character TF-IDF alone scored {baseline:.4f} on this split. Adding MiniLM after seeing that result makes this an exploratory comparison. Hybrid accuracy {accuracy:.4f}. Confusion rows are true, columns predicted.

```text
{report}
```

{matrix.to_markdown()}

## Deployment examples

After evaluation, refit the vectorizer and classifier on all tickets to cover
the small vocabulary. Scores below describe that artifact, not test accuracy.

{table.to_markdown()}

Only one primary label is learned. Alternatives are uncalibrated and overlap can
mislead on unrelated inputs. Zero matched features returns unknown. Empty or
overlength tickets are rejected. Template data cannot measure real language coverage.
"""
    (DOC / "text_report.md").write_text(doc, encoding="utf8")


if __name__ == "__main__":
    train()
