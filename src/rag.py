"""Local handbook index with original section spans and exact cosine search."""

import json
import re
from functools import cache

import numpy as np

from src.data import CLEAN, RAW
from src.encoder import embed

STORE = CLEAN / "policies.json"


def section_chunks(text):
    headers = list(re.finditer(r"^## (P\d+) - (.+)$", text, re.MULTILINE))
    chunks = []
    for i, h in enumerate(headers):
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        chunks.append(
            {
                "chunk_id": h[1],
                "policy_id": h[1],
                "title": h[2],
                "text": text[h.start() : end].strip(),
                "start": h.start(),
                "end": end,
                "policies": [h[1]],
            }
        )
    return chunks


def fixed_chunks(text):
    sections = section_chunks(text)
    return [
        {
            "chunk_id": f"F{i // 200 + 1:02}",
            "text": text[i : i + 200],
            "policies": [
                s["policy_id"]
                for s in sections
                if s["start"] < i + 200 and s["end"] > i
            ],
        }
        for i in range(0, len(text), 200)
    ]


def cosine_sim(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denominator) if denominator else 0.0


def encode(chunks):
    matrix = embed([c["text"] for c in chunks])
    assert matrix.shape == (len(chunks), 384)
    return [{**c, "vector": v.tolist()} for c, v in zip(chunks, matrix)]


def build_store():
    chunks = encode(section_chunks((RAW / "policies.md").read_text(encoding="utf8")))
    assert len(chunks) == 12
    STORE.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf8")
    index.cache_clear()


@cache
def index():
    return json.loads(STORE.read_text(encoding="utf8"))


def rank(store, score, k):
    if k < 1:
        raise ValueError("k must be positive")
    rows = [
        {**{key: v for key, v in c.items() if key != "vector"}, "score": score(c)}
        for c in store
    ]
    return sorted(rows, key=lambda row: row["score"], reverse=True)[:k]


def retrieve(query, k=3, store=None):
    if not query.strip():
        raise ValueError("Provide a question")
    vector = embed([query])[0]
    return rank(
        index() if store is None else store,
        lambda c: cosine_sim(vector, c["vector"]),
        k,
    )


if __name__ == "__main__":
    build_store()
