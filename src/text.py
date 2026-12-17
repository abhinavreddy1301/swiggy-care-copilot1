"""Text preprocessing, model comparison and local routing."""

import math
import re
from functools import cache

import pandas as pd
import snowballstemmer
from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS,
    CountVectorizer,
    TfidfVectorizer,
)

from src.data import DOC, read_tickets


def clean_text(s):
    if not isinstance(s, str):
        raise TypeError("Expected ticket text")
    s = re.sub(r"https?://\S+|www\.\S+|(?:order\s*)?#?ord\d+|[@#]\w+", " ", s.lower())
    return " ".join(re.findall("[a-z]+", s))


@cache
def stem(word):
    return snowballstemmer.stemmer("english").stemWord(word)


def preprocess(s):
    return " ".join(
        stem(w) for w in clean_text(s).split() if w not in ENGLISH_STOP_WORDS
    )


def tfidf_manual(corpus, doc_index, term):
    """Accept preprocessed documents as token lists or whitespace-delimited strings."""
    docs = [s.split() if isinstance(s, str) else s for s in corpus]
    doc = docs[doc_index]
    df = sum(term in words for words in docs)
    return doc.count(term) / len(doc) * math.log(len(docs) / df) if df and doc else 0.0


def overview(data):
    clean = data.ticket_text.map(clean_text)
    assert clean.str.fullmatch("[a-z ]+").all()
    corpus = data.ticket_text.map(preprocess).tolist()
    examples = pd.DataFrame(
        {"original": data.ticket_text, "clean": clean, "stemmed": corpus}
    )
    stats = []
    for name, vectorizer in [("BoW", CountVectorizer()), ("TF-IDF", TfidfVectorizer())]:
        matrix = vectorizer.fit_transform(corpus)
        stats.append(
            [
                name,
                len(vectorizer.vocabulary_),
                matrix.shape,
                100 * (1 - matrix.nnz / (matrix.shape[0] * matrix.shape[1])),
            ]
        )
    tokens = [s.split() for s in corpus]
    i = next(i for i, d in enumerate(tokens) if "refund" in d and len(set(d)) >= 5)
    words = tokens[i]
    scores = {w: tfidf_manual(tokens, i, w) for w in sorted(set(words))}
    df = sum("refund" in d for d in tokens)
    return f"""# Ticket classification

{data.category.value_counts().to_frame("tickets").to_markdown()}

{examples[~examples.original.str.contains("http")].head().to_markdown(index=False)}

Lowercase, strip URLs, handles, tags and order references, then keep alphabetic tokens.
Remove sklearn English stop words before Snowball stemming. Short stems merge
inflections cheaply without a dictionary. Examples versus contextual lemmas
are delivery → {stem("delivery")} vs delivery, quality → {stem("quality")} vs quality,
charged → {stem("charged")} vs charge.

## Corpus exploration only

{pd.DataFrame(stats, columns=["matrix", "vocabulary", "shape", "zero %"]).to_markdown(index=False, floatfmt=".5f")}

Manual example {data.ticket_id.iloc[i]} after preprocessing: {corpus[i]}.

TF(refund) = {words.count("refund")}/{len(words)} = {words.count("refund") / len(words):.8f}.
IDF = ln({len(tokens)}/{df}) = {math.log(len(tokens) / df):.8f}.
Product = {scores["refund"]:.8f}. This manual definition uses no smoothing or L2 normalization.

{pd.Series(scores, name="manual score").nlargest(5).to_frame().to_markdown(floatfmt=".8f")}
"""


import joblib
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from torch import nn

from src.data import LABELS, MODELS, SEED
from src.encoder import embed


def network():
    return nn.Sequential(
        nn.Linear(384, 32), nn.ReLU(), nn.Dropout(0.3), nn.Linear(32, len(LABELS))
    )


def train():
    data = read_tickets()
    y = np.array([LABELS.index(s) for s in data.category])
    train_idx, test_idx = train_test_split(
        np.arange(len(data)), test_size=0.2, random_state=SEED, stratify=y
    )
    texts = data.ticket_text.map(preprocess)
    tfidf = make_pipeline(
        TfidfVectorizer(), LogisticRegression(max_iter=1000, random_state=SEED)
    )
    tfidf.fit(texts.iloc[train_idx], y[train_idx])
    joblib.dump(tfidf, MODELS / "ticket_tfidf_v1.pkl")
    pred = {"TF-IDF": tfidf.predict(texts.iloc[test_idx])}
    vectors = torch.from_numpy(embed(data.ticket_text.map(clean_text)))
    assert vectors.shape == (len(data), 384)
    torch.manual_seed(SEED)
    net = network()
    opt = torch.optim.Adam(net.parameters(), lr=0.003)
    loss_fn = nn.CrossEntropyLoss()
    labels = torch.tensor(y[train_idx], dtype=torch.long)
    losses = {}
    net.train()
    for epoch in range(1, 101):
        opt.zero_grad()
        logits = net(vectors[train_idx])
        loss = loss_fn(logits, labels)
        loss.backward()
        opt.step()
        if epoch % 10 == 0:
            losses[epoch] = loss.item()
    torch.save(net.state_dict(), MODELS / "ticket_mlp_v1.pt")
    net.eval()
    with torch.no_grad():
        pred["MLP"] = net(vectors[test_idx]).argmax(1).numpy()
        train_f1 = f1_score(
            y[train_idx], net(vectors[train_idx]).argmax(1).numpy(), average="macro"
        )
    report = (
        overview(data)
        + f"""
## Shared stratified split

Seed 42. Fit TF-IDF on the 720 training tickets only, then logistic regression.
The second classifier uses lightly cleaned texts with 384-dimensional frozen
MiniLM vectors, Linear(384,32), ReLU, dropout 0.3 to discourage memorizing
template features and Linear(32,6). Adam learning rate 0.003, full batch,
integer targets with cross entropy on logits. Evaluation disables dropout and gradients.

{pd.Series(losses, name="training loss").rename_axis("epoch").to_frame().to_markdown(floatfmt=".6f")}
"""
    )
    comparison = pd.DataFrame(index=LABELS + ["macro"])
    for name, guess in pred.items():
        actual = y[test_idx]
        metrics = pd.DataFrame(
            dict(
                zip(
                    ["precision", "recall", "F1", "support"],
                    precision_recall_fscore_support(actual, guess),
                )
            ),
            index=LABELS,
        )
        matrix = pd.DataFrame(
            confusion_matrix(actual, guess), index=LABELS, columns=LABELS
        )
        assert matrix.sum(axis=1).eq(30).all()
        comparison[name] = list(metrics.F1) + [metrics.F1.mean()]
        report += f"""
## {name}

{metrics.to_markdown(floatfmt=".6f")}

Rows are true labels, columns predicted.

{matrix.to_markdown()}
"""
    comparison.to_csv(MODELS / "ticket_scores.csv")
    best = comparison.loc["macro"].idxmax()
    errors = {}
    for name in comparison.loc["macro"].sort_values(ascending=False).index:
        for i, g in zip(test_idx, pred[name]):
            if y[i] != g:
                ticket = data.ticket_text.iloc[i]
                cause = (
                    "Secondary complaint may dominate"
                    if "also" in ticket.lower()
                    else "Overlap or sparse wording"
                )
                errors.setdefault(ticket, [name, LABELS[y[i]], LABELS[g], cause])
    error_table = pd.DataFrame.from_dict(
        errors, orient="index", columns=["model", "true", "prediction", "likely cause"]
    )
    report += f"""
## F1 and errors

{comparison.to_markdown(floatfmt=".6f")}

Training loss moves from {losses[10]:.5f} to {losses[100]:.5f}, indicating the network learns the training patterns.
MLP training macro-F1 {train_f1:.6f} versus test {comparison.loc["macro", "MLP"]:.6f} gives a gap of {train_f1 - comparison.loc["macro", "MLP"]:.6f}, but repeated templates may conceal overfitting to wording.

Route with {best} for highest macro-F1, preferring cheaper TF-IDF on ties.
This required choice uses test scores and can overstate future performance.
Distinct errors without embedded URLs follow, starting with the stronger classifier.

{error_table[~error_table.index.str.contains("http")].rename_axis("ticket").to_markdown()}
"""
    (DOC / "text_report.md").write_text(report, encoding="utf8")
    print(comparison, len(errors))


@cache
def ticket_model():
    choice = (
        pd.read_csv(MODELS / "ticket_scores.csv", index_col=0).loc["macro"].idxmax()
    )
    if choice == "TF-IDF":
        return joblib.load(MODELS / "ticket_tfidf_v1.pkl")
    net = network()
    net.load_state_dict(
        torch.load(MODELS / "ticket_mlp_v1.pt", weights_only=True, map_location="cpu")
    )
    return net.eval()


def classify_ticket(text):
    if not isinstance(text, str) or len(text) > 5000 or not clean_text(text):
        raise ValueError("Supply readable text up to 5000 characters")
    model = ticket_model()
    if isinstance(model, nn.Module):
        with torch.no_grad():
            scores = (
                model(torch.from_numpy(embed([clean_text(text)]))).softmax(1)[0].numpy()
            )
    else:
        x = model[0].transform([preprocess(text)])
        if not x.nnz:
            return "unknown", 0.0
        scores = model[1].predict_proba(x)[0]
    return LABELS[scores.argmax()], float(scores.max())


if __name__ == "__main__":
    train()
