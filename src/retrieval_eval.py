"""Reproduce the assignment's labelled retrieval and refusal checks."""

import re

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

from src.data import CLEAN, DOC, RAW, ROOT
from src.llm import INSUFFICIENT, MIN_SCORE, answer
from src.rag import cosine_sim, encode, fixed_chunks, index, rank, retrieve

OUTSIDE = [
    "What is the capital of Australia?",
    "Recommend a good laptop under 60000 rupees",
    "How do I invest in mutual funds?",
]
GAPS = [
    "wait vs delay, food distracts toward quality",
    "bank money back vs approved refunds",
    "forgot raita vs missing item",
    "soggy biryani vs food quality",
    "debited vs deducted",
    "rupees vs INR",
    "changed mind vs cancellation",
    "coupons vs promo codes",
    "SIM vs mobile",
    "freezes vs freezing",
    "small orders vs minimum spend",
    "unsolved issue vs escalation",
]


def words(s):
    return set(re.findall(r"\w+", s.lower())) - ENGLISH_STOP_WORDS


def evaluate():
    qs = pd.read_csv(ROOT / "src/queries.tsv", sep="\t", header=None).values.tolist()
    sections = index()
    fixed = encode(fixed_chunks((RAW / "policies.md").read_text(encoding="utf8")))
    vectors = [s["vector"] for s in sections]
    reference = cosine_similarity(vectors)
    delta = max(
        abs(cosine_sim(a, b) - reference[i, j])
        for i, a in enumerate(vectors)
        for j, b in enumerate(vectors)
    )
    assert delta <= 1e-6
    counts = {name: [0, 0] for name in ["Section", "Fixed", "Keyword"]}
    rows = []
    checks = []
    for i, (q, expected) in enumerate(qs):
        terms = words(q)
        results = [
            retrieve(q),
            retrieve(q, store=fixed),
            rank(sections, lambda c, terms=terms: len(terms & words(c["text"])), 3),
        ]
        row = [q, expected]
        for method, hits in zip(counts, results):
            row.append(hits[0]["chunk_id"])
            for j, k in enumerate([1, 3]):
                counts[method][j] += int(
                    any(expected in hit["policies"] for hit in hits[:k])
                )
        row.append(GAPS[i])
        rows.append(row)
    scores = pd.DataFrame(counts, index=["hit@1", "hit@3"]).T
    scores.to_csv(CLEAN / "retrieval_scores.csv")
    for q, expected in qs + [(q, None) for q in OUTSIDE]:
        first = retrieve(q)[0]
        reply = answer(q)
        checks.append(
            [
                q,
                expected,
                first["score"],
                reply,
                reply.endswith(f"[{expected}]") if expected else reply == INSUFFICIENT,
            ]
        )
    metrics = scores.map(lambda n: f"{n}/12 ({n / 12:.2%})")
    snippets = "\n".join(
        c["chunk_id"] + " " + repr(c["text"])
        for c in fixed
        if c["text"][-1].isalpha() and len(c["text"]) == 200
    )
    report = f"""# Policy retrieval

{len(sections)} sections preserve IDs and conditions. {len(fixed)} sequential
200-character slices can disconnect headings, amounts and exceptions.
Examples of broken boundaries follow (escaped newlines).

```text
{chr(10).join(snippets.splitlines()[:3])}
```

MiniLM all-MiniLM-L6-v2 encodes both sets into 384 columns. Store sections
in data/processed/policies.json. Maximum absolute difference from sklearn
across {len(vectors) ** 2} cosine pairs was {delta:.3e}.

## Retrieval

Fixed hits require any character overlap with the expected section.
Keyword scores count distinct non-stopword matches, ties in handbook order.
Each row gives the top result and vocabulary cues for interpreting misses.
F08 misses Gold because payment wording attracts the search to cash rules.
The unresolved issue lacks an explicit escalation cue and is mistaken for an item complaint.
Fixed slice coverage (overlap IDs) follows.

{pd.DataFrame([[c["chunk_id"], ", ".join(c["policies"])] for c in fixed], columns=["slice", "policies"]).to_markdown(index=False)}

{pd.DataFrame(rows, columns=["query", "gold", "section", "fixed", "keyword", "wording gap"]).to_markdown(index=False)}

{metrics.to_markdown()}

## Grounding

MIN_SCORE = {MIN_SCORE}. The highest outside score was {max(r[2] for r in checks[12:]):.6f}
and the lowest in-scope score was {min(r[2] for r in checks[:12]):.6f}.
A cutoff in the gap rejects these controls. The sample is small and this
choice cannot guarantee correct refusal for other topics.
Correct citations {sum(r[4] for r in checks[:12])}/12.
Wrongly refused {sum(r[3] == INSUFFICIENT for r in checks[:12])}/12.
Correct refusals {sum(r[4] for r in checks[12:])}/3.

{pd.DataFrame(checks, columns=["query", "gold", "score", "mock response", "correct"]).to_markdown(index=False, floatfmt=".6f")}

## Retrieval versus fine-tuning

- The delivery thresholds of 30 and 60 minutes may change.
- Update the authoritative text and rebuild the index when they change.
- Review the compensation tool against the revised thresholds as well.
- Each quote has a source that an auditor can check directly.
- Retraining on every policy edit would be slower and risks stale facts.
- Retrieval can still confuse a wait with food quality or miss implicit escalation.
- For refund likelihood, a classifier can learn patterns from labelled orders.
- A policy paragraph alone cannot estimate those probabilities.
"""
    (DOC / "rag_report.md").write_text(report, encoding="utf8")
    print(metrics)


if __name__ == "__main__":
    evaluate()
