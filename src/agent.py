"""Route verified order data, handbook evidence and memory into a cited answer."""

import json
import re

from src import tools
from src.llm import build_prompt, mock_llm, MIN_SCORE
from src.memory import Memory
from src.text import classify_ticket

TOPICS = {
    "late_delivery": "late delivery compensation",
    "wrong_or_missing_item": "missing or wrong items",
    "payment_failure": "payment failed amount deducted",
    "refund_status": "refund timeline",
    "food_quality": "food quality",
    "app_or_account": "app problems",
}


def run_agent(message, session: Memory):
    with session.lock:
        return _respond(message, session)


def _respond(message, session):
    trace = []

    def refuse(reason):
        return {"answer": reason, "trace": trace, "error": reason}

    def call(tool, value, rule):
        result = tool(value)
        trace.append(
            {
                "thought": rule,
                "action": tool.__name__,
                "action_input": value,
                "observation": result,
            }
        )
        return result

    if not isinstance(message, str) or not message.strip() or len(message) > 5000:
        return refuse("Please send a message of 1 to 5000 characters.")
    ids = re.findall(r"\bORD(?!ER|INARY)\w*", message.upper())
    if len(ids) > 1 or ids and not re.fullmatch(r"ORD[0-9]{6}", ids[0]):
        return refuse("Please supply one valid ID like ORD000123.")
    try:
        category, confidence = classify_ticket(message)
    except ValueError:
        if not ids:
            return refuse("Please include readable words.")
        # A bare ID survives validation even when normalization strips all words.
        category, confidence = "unknown", 0.0
    perception = {
        "text": message,
        "order_id": ids[0] if ids else None,
        "category": category,
        "confidence": confidence,
    }
    text = message.lower()
    facts = session.key_facts
    wants_facts = bool(
        re.search(r"my name\?|what is my name|which order|remind me|my city", text)
    )
    wants_recall = bool(
        re.search(r"ask earlier|asked earlier|previous question|earlier about", text)
    )
    risk = bool(re.search(r"\b(risk|likely|probability|predict\w*|chance)\b", text))
    late = bool(re.search(r"\b(late|lateness|delay\w*|compensation|wait\w*)\b", text))
    oid = perception["order_id"]
    if not oid and (late or risk):
        oid = facts.get("order_id", None)
    evidence = []
    if oid:
        details = call(
            tools.get_order_details, oid, "Validate the order before using it"
        )
        if "error" in details:
            return refuse("Sorry, order not found. Please check the order ID.")
        credit = call(
            tools.check_delay_compensation, oid, "Check the P01 delivery thresholds"
        )
        summary = f"{oid} has a delay of {credit['delay_min']} minutes. P01 wallet compensation is INR {credit['amount_inr']}."
        if risk:
            prediction = call(tools.predict_refund_risk, oid, "Report model v2 risk")
            summary += f" Predicted request probability {prediction['probability']:.2%}. Risk flag {prediction['flag']}. This is not approval."
        evidence.append({"policy_id": "P01", "text": summary})
    session.update_facts(message, oid)
    recalled = session.recall(message)
    view = session.history_for_prompt()
    history = {"facts": facts.copy(), "buffer": view, "recalled": recalled}
    source = "tools"
    if wants_recall:
        source = "vector memory"
        memory = "I have no earlier question to recall."
        if recalled:
            match = recalled[0]
            memory = f"Turn {match['turn']} (similarity {match['score']:.6f}): {match['text']}"
        evidence.insert(0, {"source": "MEMORY", "text": memory})
    elif wants_facts or (
        not oid and re.search(r"\b(i am|my name is)\b", text) and "?" not in text
    ):
        source = "key facts"
        memory = f"Name {facts.get('name', 'unknown')}, city {facts.get('city', 'unknown')}, last order {facts.get('order_id', 'unknown')}."
        evidence.insert(0, {"source": "MEMORY", "text": memory})
    elif risk and not oid:
        return refuse("Please provide a valid order ID to check risk.")
    elif (
        not oid
        or late
        or re.search(
            r"policy|refund timeline|cancel|promo|cash on delivery|gold|item|app\b",
            text,
        )
    ):
        query = message
        if late:
            query += " late delivery compensation"
        elif re.fullmatch(
            r"(what about |how about )?(upi|card|wallet)\??", text
        ) and any("[P02]" in h["text"] for h in view):
            query += " refund timeline"
        elif "?" not in text and confidence >= 0.5:
            query += " " + TOPICS.get(category, "")
        hits = call(
            tools.search_policy, query, "Search the handbook for relevant guidance"
        )["results"]
        if hits and hits[0]["score"] >= MIN_SCORE:
            evidence.extend(hits)
    # Keep structured observations behind the primary answer source.
    if evidence:
        for item in trace:
            evidence.append(
                {"source": "MEMORY", "text": json.dumps(item["observation"])}
            )
    reply = mock_llm(build_prompt(message, evidence, history))
    session.remember(message, reply)
    return {
        "answer": reply,
        "trace": trace,
        "input": perception,
        "recalled": recalled,
        "source": source,
        "buffer_tokens": sum(len(h["text"].split()) for h in view),
        "dropped": len(view) < len(session.buffer) - 2,
    }
