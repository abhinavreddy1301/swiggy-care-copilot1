"""Extract the first tagged source. Never contact an external service."""

import json
import re

from src.data import ROOT
from src.rag import retrieve

MIN_SCORE = 0.25
INSUFFICIENT = "No policy found for this question."
TEMPLATE = (ROOT / "prompts/system_prompt.md").read_text(encoding="utf8")


def build_prompt(query, chunks, history):
    lines = []
    for chunk in chunks:
        tag = (
            chunk.get("policy_id")
            or chunk.get("chunk_id")
            or chunk.get("source", "MEMORY")
        )
        text = " ".join(chunk["text"].split())
        if text:
            lines.append(f"[{tag.strip('[]')}] {text}")
    if not lines:
        lines.append("INSUFFICIENT")
    if history:
        lines.append("[MEMORY] " + json.dumps(history, ensure_ascii=False))
    return TEMPLATE.format(
        query=json.dumps(query, ensure_ascii=False), context="\n".join(lines)
    )


def mock_llm(prompt):
    context = prompt.partition("\nContext\n")[2].partition("\nConstraint\n")[0]
    first = context.partition("\n")[0]
    match = re.fullmatch(r"\[(P\d+|MEMORY)\] (.+)", first)
    if not match:
        return INSUFFICIENT
    source, text = match.groups()
    return " ".join(text.split()[:78]) + f" [{source}]"


def answer(query):
    hits = retrieve(query)
    chunks = hits if hits and hits[0]["score"] >= MIN_SCORE else []
    return mock_llm(build_prompt(query, chunks, []))
