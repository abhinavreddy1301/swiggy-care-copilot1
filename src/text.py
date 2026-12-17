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
from src.data import read_tickets, DOC


def clean_text(s):
    if not isinstance(s, str):
        raise ValueError("Expected ticket text")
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

{examples.head().to_markdown(index=False)}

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


if __name__ == "__main__":
    (DOC / "text_report.md").write_text(overview(read_tickets()), encoding="utf8")
