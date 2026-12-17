"""Capture actual loopback HTTP exchanges and compare warmed inference paths."""

import json
import tempfile
from pathlib import Path
from time import perf_counter

import httpx
import numpy as np
import pandas as pd

from src.data import CLEAN, DOC
from src.predict import predict_batch, predict_one


def log():
    source = CLEAN / "orders_clean.csv"
    rows = (
        pd.read_csv(source)
        .drop(columns="refund_requested")
        .head(100)
        .to_dict("records")
    )
    cases = [
        ("predict-risk", rows[0], 200),
        ("predict-risk", rows[1], 200),
        ("predict-risk", dict(rows[0], promised_eta_min=0), 422),
        ("triage", {"ticket_text": "My app keeps crashing."}, 200),
        (
            "triage",
            {"ticket_text": "My UPI payment was deducted but order was not confirmed."},
            200,
        ),
        ("triage", {"ticket_text": " "}, 422),
        (
            "ask",
            {"message": "My order ORD000266 was very late.", "session_id": "demo"},
            200,
        ),
        (
            "ask",
            {"message": "Will I get any compensation for it?", "session_id": "demo"},
            200,
        ),
        ("ask", {"message": "Where is ORD00026?", "session_id": "demo"}, 422),
    ]
    report = """# Local API evidence

Run in separate terminals from the repository root in the active environment.

```text
python -m uvicorn app:app --host 127.0.0.1 --port 8765
python -m src.benchmark
```

Elapsed times include client and loopback overhead on this machine.
"""
    with httpx.Client(
        base_url="http://127.0.0.1:8765", trust_env=False, timeout=60
    ) as client:
        health = client.get("/health").raise_for_status().json()
        assert health["model_version"] == "v2"
        report += f"\nGET /health returned 200\n\n```json\n{json.dumps(health)}\n```\n"
        for route, body, status in cases:
            start = perf_counter()
            response = client.post("/" + route, json=body)
            ms = 1000 * (perf_counter() - start)
            assert response.status_code == status, response.text
            report += f"\n## POST /{route} · expected {status}, actual {response.status_code} · {ms:.3f} ms\n"
            for key, value in [("Request", body), ("Response", response.json())]:
                report += f"\n{key}\n\n```json\n{json.dumps(value, indent=2)}\n```\n"
    predict_one(rows[0])
    start = perf_counter()
    one = [predict_one(row) for row in rows]
    single_ms = 1000 * (perf_counter() - start)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "risk.csv"
        start = perf_counter()
        batch = predict_batch(source, out)
        batch_ms = 1000 * (perf_counter() - start)
        assert len(batch) == 4000
        delta = np.max(np.abs(one - batch[:100]))
        assert delta <= 1e-9
        np.testing.assert_allclose(
            pd.read_csv(out).probability, batch, rtol=0, atol=1e-6
        )
    report += f"""
## Warm in-process benchmark

| Mode | Orders | Total ms | Mean ms/order |
|---|---:|---:|---:|
| predict_one | 100 | {single_ms:.4f} | {single_ms / 100:.6f} |
| predict_batch including CSV I/O | 4000 | {batch_ms:.4f} | {batch_ms / 4000:.6f} |

Maximum in-memory probability difference across the first 100 orders was {delta:.3e}.

- Live support needs one immediate risk estimate for an active conversation.
- Individual scoring avoids waiting to fill a batch.
- Use batch mode to prepare a nightly review queue of delivered orders.
- Vectorized features and one model call amortize overhead across the file.
"""
    (DOC / "api_log.md").write_text(report, encoding="utf8")
    print(report.split("## Warm")[-1])


if __name__ == "__main__":
    log()
