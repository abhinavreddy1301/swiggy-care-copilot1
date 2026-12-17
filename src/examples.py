"""Generate the scripted transcript and verify fresh-session examples."""

import pandas as pd

from src.agent import run_agent
from src.data import DOC, ROOT
from src.memory import Memory


def script(name):
    return (ROOT / "src" / name).read_text(encoding="utf8").splitlines()


def actions(result):
    return [entry["action"] for entry in result["trace"]]


def scenarios():
    expected = [(104, 100), (58, 50), (30, 50), (29, 0), (8, 0)]
    rows = []
    for i, q in enumerate(script("scenarios.txt")):
        r = run_agent(q, Memory())
        calls = actions(r)
        amount = "N/A"
        if i < 5:
            credit = r["trace"][1]["observation"]
            amount = credit["amount_inr"]
            ok = (credit["delay_min"], amount) == expected[i] and "[P01]" in r["answer"]
        elif i == 5:
            ok = calls == ["get_order_details"] and "error" in r
        elif i == 6:
            ok = not calls and "error" in r
        else:
            ok = calls == ["search_policy"] and "[P02]" in r["answer"]
        rows.append([q, ", ".join(calls) or "none", amount, r["answer"], ok])
    return pd.DataFrame(rows, columns=["message", "tools", "INR", "answer", "matches"])


def report():
    session = Memory()
    transcript = []
    for q in script("dialogue.txt"):
        r = run_agent(q, session)
        recall = ", ".join(f"{m['turn']} ({m['score']:.6f})" for m in r["recalled"])
        transcript.append(
            [
                q,
                r["answer"],
                ", ".join(actions(r)) or "none",
                r["source"],
                r["buffer_tokens"],
                r["dropped"],
                recall,
            ]
        )
    table = pd.DataFrame(
        transcript,
        index=range(1, 13),
        columns=[
            "user",
            "answer",
            "tools",
            "source",
            "tokens",
            "dropped",
            "recalled (score)",
        ],
    )
    cases = scenarios()
    invalid = []
    for q in ["ORD00026", "   ", "ORD999999"]:
        r = run_agent(q, Memory())
        invalid.append([repr(q), actions(r), r["answer"]])
    doc = f"""# Care agent

## Routing rules

Perceive raw text, ID and predicted class. Apply validation and routing rules,
execute tools, then render the first tagged source with the deterministic mock.
Trace entries include thought (rule label), action, action_input and observation.

| Condition | Operation |
|---|---|
| Blank, malformed or multiple IDs | Refuse without tools |
| Explicit ID or remembered ID for delay, compensation or risk | get_order_details first, stop if unknown |
| Confirmed ID, any class | check_delay_compensation using actual minus promised, P01 |
| Risk request with known order | predict_refund_risk with model v2 |
| Earlier question or identity query | Put vector recall or facts first as MEMORY |
| Policy question or complaint | search_policy, enrich delays and confident declarative complaints with topic cues |
| Other message without an order | Search with the same minimum similarity gate |

## Single session

The prompt includes key facts, recent role/text messages and two similar earlier
turns. Tokens count whitespace-separated message words before adding the current turn.
Turn 3 uses the stored order to call P01. Turn 11 reads facts outside the
truncated buffer. Turn 12 uses the vector match to turn 6.

{table.to_markdown()}

## Fresh sessions

{cases.to_markdown(index=False)}

## Refusals

{pd.DataFrame(invalid, columns=["input", "actions", "reply"]).to_markdown(index=False)}

## Single agent or several

- One router can execute all four local tools with low overhead.
- A shared session keeps order references consistent.
- A single trace makes refusal order easy to audit.
- Splitting would add handoffs and duplicate state for this small workflow.
- Separate agents would help if policy and risk needed distinct access controls.
- A triage agent would pass category and validated ID to the risk agent.
- Policy search would receive only a redacted question and return cited evidence.
- A coordinator would merge the risk flag and evidence for human review.
"""
    (DOC / "agent_report.md").write_text(doc, encoding="utf8")
    print(table.answer.to_string(), cases.matches.tolist())
    assert cases.matches.all()


if __name__ == "__main__":
    report()
