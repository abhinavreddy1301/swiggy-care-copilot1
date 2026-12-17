"""One in-process conversation. Keep full recall independent of the prompt budget."""

import re
from threading import RLock

from src.encoder import embed
from src.rag import cosine_sim

MAX_CONTEXT_TOKENS = 150


class Memory:
    def __init__(self):
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.lock = RLock()

    def update_facts(self, text, order_id=None):
        name = re.search(r"\b(?:i am|my name is)\s+([a-z'-]+)", text, re.IGNORECASE)
        city = re.search(r"\bfrom\s+([a-z'-]+)", text, re.IGNORECASE)
        if name:
            self.key_facts["name"] = name[1].title()
        if city and city[1].lower() not in {"my", "the", "a"}:
            self.key_facts["city"] = city[1].title()
        if order_id:
            self.key_facts["order_id"] = order_id

    def remember(self, user, answer):
        self.buffer.extend(
            [{"role": "user", "text": user}, {"role": "AI", "text": answer}]
        )
        self.vector_memory.append(
            {
                "turn": len(self.vector_memory) + 1,
                "text": user,
                "vector": embed([user])[0],
            }
        )

    def history_for_prompt(self):
        view = []
        used = 0
        for item in reversed(self.buffer):
            length = len(item["text"].split())
            if used + length > MAX_CONTEXT_TOKENS:
                break
            view.append(item)
            used += length
        return view[::-1]

    def recall(self, query, k=2):
        if not self.vector_memory:
            return []
        q = embed([query])[0]
        matches = [
            {
                "turn": row["turn"],
                "text": row["text"],
                "score": cosine_sim(q, row["vector"]),
            }
            for row in self.vector_memory
        ]
        return sorted(matches, key=lambda m: m["score"], reverse=True)[:k]
