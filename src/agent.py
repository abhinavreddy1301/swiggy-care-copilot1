"""Deterministic routing. Never executes order or payment operations."""

import re

from src import memory, tools
from src.llm import INSUFFICIENT


def chat(session_id, message):
    if (
        not isinstance(message, str)
        or not message.strip()
        or len(message) > 5000
        or not session_id.strip()
    ):
        raise ValueError("Supply a session and a message of 1–5000 characters")
    turns = memory.history(session_id)
    previous = turns[-1] if turns else {}
    ids = re.findall(r"\bORD(?!ER|INARY)\w*", message.upper())
    if len(ids) > 1 or (ids and not re.fullmatch(r"ORD[0-9]{6}", ids[0])):
        raise ValueError("Use one ID like ORD000123")
    order_id = ids[0] if ids else previous.get("order_id")
    if ids and order_id not in tools.orders().index:
        raise LookupError("Unknown synthetic order ID")
    intents = []
    results = []
    replies = []
    citations = []
    categories = []
    for part in re.split(
        r"\s+(?:and also|also|and|but also)\s+|[;.!?]+\s+",
        message.strip(),
        flags=re.IGNORECASE,
    ):
        q = part.strip(" ,.!?")
        if not q:
            continue
        if re.search(
            r"\b(risk|likely|predict\w*|probability|chance\w*)\b", q, re.IGNORECASE
        ) and (order_id or re.search("refund|order", q, re.IGNORECASE)):
            intents.append("refund_risk")
            if not order_id:
                replies.append(
                    "Please include an order ID like ORD000123 for risk prediction."
                )
            else:
                risk = tools.predict_refund_risk_tool(order_id)
                results.append(
                    {
                        "tool": "predict_refund_risk_tool",
                        "order_id": order_id,
                        "result": risk,
                    }
                )
                replies.append(
                    f"{order_id} has {risk['risk'].lower()} predicted request risk ({risk['probability']:.1%}). This does not determine approval."
                )
            continue
        if re.fullmatch(
            r"(?:and |what about |how about |for )?(?:a |my )?(card|upi|wallet)(?: instead)?",
            q,
            re.IGNORECASE,
        ) and "P02" in previous.get("citations", []):
            q = f"How long does a {q} refund take?"
        is_question = re.match(
            r"^(how|what|when|can|could|which|do|does|is|are|will|why|tell|explain|policy)\b",
            q,
            re.IGNORECASE,
        )
        if not is_question:
            ticket = tools.classify_ticket_tool(q)
            intents.append("ticket")
            categories.append(ticket["category"])
            results.append({"tool": "classify_ticket_tool", "result": ticket})
            replies.append("Ticket category: " + ticket["category"])
        hits = tools.retrieve_policy_tool(q)
        results.append({"tool": "retrieve_policy_tool", "result": hits})
        answer = tools.answer_policy_question_tool(q, hits)
        results.append({"tool": "answer_policy_question_tool", "result": answer})
        intents.append("policy")
        if answer != INSUFFICIENT:
            citations.append(answer[1:4])
        if re.search(r"where is my refund|refund status", q, re.IGNORECASE):
            replies.append("I cannot check individual refund status.")
        replies.append(answer)
    if not intents:
        raise ValueError("Please include a question or complaint")
    response = "\n".join(dict.fromkeys(replies))
    citations = list(dict.fromkeys(citations))
    memory.save(session_id, message, response, categories, order_id, citations)
    return {
        "session_id": session_id,
        "response": response,
        "detected_intent": list(dict.fromkeys(intents)),
        "tool_results": results,
        "citations": citations,
    }
