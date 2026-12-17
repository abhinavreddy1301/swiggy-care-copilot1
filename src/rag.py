"""Exact cosine search across the small handbook."""

import re
from functools import cache

from src.data import RAW
from src.encoder import embed


@cache
def index():
    handbook = (RAW / "policies.md").read_text(encoding="utf8")
    chunks = []
    for section in re.split(r"^## ", handbook, flags=re.MULTILINE)[1:]:
        header, text = section.strip().split("\n", 1)
        pid, title = header.split(" - ", 1)
        if not re.fullmatch(r"P\d+", pid) or not text.strip():
            raise ValueError("Invalid policy heading or body")
        chunks.append({"policy_id": pid, "title": title, "text": text.strip()})
    if not chunks or len({c["policy_id"] for c in chunks}) != len(chunks):
        raise ValueError("Missing or duplicate handbook sections")
    return chunks, embed([c["title"] + ". " + c["text"] for c in chunks])


def retrieve_policy(question, k=3):
    if not isinstance(question, str) or not question.strip() or not 1 <= k <= 12:
        raise ValueError("Supply a question and k between 1 and 12")
    chunks, vectors = index()
    scores = vectors @ embed([question.strip()])[0]
    return [
        {**chunks[i], "score": round(float(scores[i]), 6)}
        for i in scores.argsort()[::-1][:k]
    ]
