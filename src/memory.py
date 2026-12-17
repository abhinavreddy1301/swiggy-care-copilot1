"""Local history with parameterized queries and one connection per operation."""

import json
import re
import sqlite3
from contextlib import closing

from src.data import ROOT

DB = ROOT / "care.sqlite3"


def execute(sql, args):
    with closing(sqlite3.connect(DB)) as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS turns (id INTEGER PRIMARY KEY, session TEXT, payload TEXT)"
        )
        return conn.execute(sql, args).fetchall()


def save(session_id, question, response, categories, order_id, citations):
    question = re.sub(r"\S+@\S+|\b\d{10,}\b", "[redacted]", question)
    payload = {
        "question": question,
        "response": response,
        "categories": categories,
        "order_id": order_id,
        "citations": citations,
    }
    execute(
        "INSERT INTO turns(session,payload) VALUES (?,?)",
        (session_id, json.dumps(payload)),
    )


def history(session_id):
    rows = execute(
        "SELECT payload FROM turns WHERE session=? ORDER BY id", (session_id,)
    )
    return [json.loads(row[0]) for row in rows]


def clear(session_id):
    execute("DELETE FROM turns WHERE session=?", (session_id,))
