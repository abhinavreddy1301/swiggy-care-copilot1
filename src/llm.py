"""Extractive deterministic mock. Topic checks constrain what can be quoted."""

import re

from src.data import DOC, ROOT
from src.rag import index, retrieve_policy

SYSTEM = (ROOT / "prompts/system_prompt.md").read_text(encoding="utf8")
INSUFFICIENT = "Sorry, the handbook has insufficient evidence to answer that question."
# Topic cues contain no policy terms such as amounts or deadlines.
TOPICS = {
    "P01": r"late|delay\w*|eta|overdue",
    "P02": r"refunds?|money back",
    "P03": r"missing|incorrect|wrong|incomplete",
    "P04": r"quality|cold|stale|spoiled|spilled|unhygienic|rotten|burnt|undercooked|hair",
    "P05": r"debited|charged|deducted|reversal|failed|failure|unconfirmed|payment pending",
    "P06": r"cash|cod",
    "P07": r"cancel\w*",
    "P08": r"promo|coupon\w*|discount\w*|cashback",
    "P09": r"locked|login|log in|mobile|phone|otp|password|sign.in",
    "P10": r"crash\w*|freez\w*|blank|frozen|app problems",
    "P11": r"gold|membership",
    "P12": r"escalat\w*|unresolved|high refund risk|senior care",
}


def build_prompt(question, retrieved_policies):
    evidence = "\n".join(f"[{p['policy_id']}] {p['text']}" for p in retrieved_policies)
    return f"{SYSTEM}\nEvidence\n{evidence}\nQuestion\n{question}"


def mock_llm(question, retrieved_policies):
    if not retrieved_policies or not question.strip():
        return INSUFFICIENT
    chunks, _ = index()
    sources = {p["policy_id"]: p["text"] for p in chunks}
    for p in retrieved_policies:
        pid = p.get("policy_id")
        if (
            pid not in TOPICS
            or p.get("text") != sources.get(pid)
            or p.get("score", 0) < 0.32
        ):
            continue
        if re.search(r"\b(?:" + TOPICS[pid] + r")\b", question, re.IGNORECASE):
            return f"[{pid}] {p['text']}"
    return INSUFFICIENT


def report():
    questions = [
        "My food arrived 50 minutes late.",
        "How long does a card refund take?",
        "One item is missing from my order.",
        "My food was stale.",
        "My UPI payment was deducted but order was not confirmed.",
        "Can I pay cash on delivery?",
        "Can I cancel my order?",
        "Can I combine promo codes?",
        "How do I change my mobile number?",
        "My app keeps crashing.",
        "What are Gold membership benefits?",
        "How is an unresolved ticket escalated?",
        "Can I book a flight?",
    ]
    doc = """# Local handbook retrieval

One heading per chunk preserves all exceptions. Embed title plus body using
sentence-transformers/all-MiniLM-L6-v2 (384 dimensions, packaged safetensors).
Cache in memory. Rank by exact cosine via dot product on unit vectors. Scores
are similarities, not probabilities. Quote the first verified chunk in the top
three with a matching topic and cosine at least 0.32. This heuristic can miss
paraphrases or retrieve related but incomplete rules. No personal lookup.
The prompt builder exposes the evidence for inspection. The deterministic
renderer enforces the citation and abstention rules directly.

"""
    for q in questions:
        hits = retrieve_policy(q)
        answer = mock_llm(q, hits)
        ranking = ", ".join(f"{h['policy_id']} ({h['score']:.3f})" for h in hits)
        print(q, ranking, answer[:6])
        doc += f"## {q}\n\n{ranking}\n\n{answer}\n\n"
    (DOC / "rag_report.md").write_text(doc.rstrip() + "\n", encoding="utf8")


if __name__ == "__main__":
    report()
