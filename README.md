# Swiggy Care Copilot
Predict refund risk, triage tickets and answer from policy.

An academic prototype using only synthetic Swiggy-style data. It is unaffiliated
with Swiggy and has no connection to its internal systems. It cannot issue a
refund, modify an order or see the status of a real account.

## What it solves

Support staff face three different questions. Which delivered orders might lead
to a refund request? What is a customer complaining about? What does the
handbook actually say? This project keeps those answers distinct and presents
them together through one local FastAPI application.

## Quick start on Windows

Use 64-bit Python 3.12 and PowerShell at the repository root. Use a short
checkout path on Windows to avoid path length limits. The first installation
requires Internet access for PyPI and the PyTorch CPU wheel index. The pinned
gt-all-minilm-l6-v2 distribution bundles the MiniLM weights and tokenizer.
Model inference and Swagger assets work offline. No API keys are needed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
uvicorn app:app --reload
```

If activation is restricted, replace python with .\.venv\Scripts\python.exe
and use its -m uvicorn option. On Linux x86-64 use Python 3.12 to create
the environment and run `source .venv/bin/activate` instead.
Open Swagger at `http://127.0.0.1:8000/docs`. Wait for application startup
to finish. Stop with Ctrl+C. Keep this unauthenticated prototype local.

## Architecture and six parts

FastAPI validates JSON with Pydantic. The chat router calls the same underlying
functions as the standalone endpoints. The MiniLM encoder is shared between
classification and search. Startup loads both classifiers, order lookup and
policy vectors once per process.

| Part | Implementation | Output and evidence |
|---|---|---|
| A · Prepare | src/generate_data.py, data.py and features.py | data/raw, data/processed, [audit](docs/data_audit.md), [EDA](docs/eda_findings.md) |
| B · Score | src/segments.py, train.py and predict.py | KMeans customer profiles, [registry](models/model_registry.md), [model comparison](docs/modelling_report.md) |
| C · Triage | src/text.py and encoder.py | [Six-class evaluation](docs/text_report.md) |
| D · Retrieve | src/rag.py, llm.py and prompts/system_prompt.md | [Policy quotations](docs/rag_report.md) |
| E · Coordinate | src/tools.py, memory.py, agent.py and examples.py | [Recorded conversation](docs/agent_report.md) |
| F · Serve | app.py and tests/ | [Recorded API checks](docs/api_log.md) |

The implementation uses pandas and NumPy for preparation, scikit-learn and
XGBoost for modelling, PyTorch and Sentence Transformers on CPU, and SQLite
for memory. notebooks/ is available for exploration. All required steps run
as scripts. requirements.txt pins direct dependencies. Only load trusted joblib files.

## Reproduce the analysis

The repository includes the data and trained artifacts. To rebuild, stop the
server and run these commands from the root in a fresh copy. The supplied
generator rewrites the three synthetic raw files using seed 2604. Skip the
first command to preserve existing raw data. Downstream modules only read it.
Run the commands in order and restart the server after rebuilding.

```powershell
python src/generate_data.py
python -m src.data
python -m src.train
python -m src.text
python -m src.llm
python -m src.examples
python -m tests.test_api
python -m pytest -q
```

## API reference

| Method | Route | Input and result |
|---|---|---|
| GET | / | Project and route list |
| GET | /health | Startup status, model flags and counts |
| POST | /predict-refund | Delivery features → probability, band, prediction and signed log-odds contributions |
| POST | /classify-ticket | ticket_text → ranked labels and confidence |
| POST | /retrieve-policy | question and optional k (1–12) → ranked sections and cosine scores |
| POST | /chat | session_id and message → intents, tool results, response and citations |

Try these requests in a second PowerShell window while the server runs.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/health"
Invoke-RestMethod "$base/chat" -Method Post -ContentType application/json -Body '{"session_id":"demo","message":"Is order ORD000123 likely to get a refund?"}'
Invoke-RestMethod "$base/classify-ticket" -Method Post -ContentType application/json -Body '{"ticket_text":"My app keeps crashing."}'
Invoke-RestMethod "$base/retrieve-policy" -Method Post -ContentType application/json -Body '{"question":"How long does a card refund take?","k":1}'
$order = @{
  actual_delivery_min=75
  promised_eta_min=30
  order_hour=20
  weather='Rain'
  membership_level='Gold'
  payment_mode='UPI'
  city_tier='Metro'
  orders_last_90d=14
  customer_tenure_days=450
  order_value_inr=400
  avg_order_value_inr=325
  delivery_distance_km=3.2
  restaurant_rating=4.2
  items_count=3
}
Invoke-RestMethod "$base/predict-refund" -Method Post -ContentType application/json -Body ($order | ConvertTo-Json)
```

For batch scoring pass a list of dictionaries to
`src.predict.predict_refund_risk`. Medium starts at 0.09 and High at 0.18.
Use keyword arguments medium and high to change these cutoffs.
Positive contributions raise predicted log odds relative to the intercept.
Only the four largest absolute contributions are shown. They are associations.

## Reading the results

- After duplicate removal, 427 of 4,000 orders had refund requests. No customer
  crosses the training, validation and test boundaries. Validation F1 selected
  logistic regression. Of 802 test orders it flagged 132, including 44 of 86
  actual requests. ROC-AUC was 0.7620. Use human review given the false alarms
  and missed requests. Delivery time must already be known.
- Ticket evaluation holds out 12 primary templates across six labels. Character
  TF-IDF plus MiniLM reached 79.40% accuracy on 233 tickets. This exploratory
  split informed model design. The saved model was refitted on all 900 tickets.
  Scores are uncalibrated. Synthetic templates cover limited English phrasing.
- Retrieval always returns nearest neighbors. The mock assistant checks topic,
  similarity and source text before quoting a section. Weak evidence can lead
  to abstention. Related but incomplete rules can still be selected.
- Use synthetic messages only. The local care.sqlite3 file persists between
  restarts. Session IDs separate conversations but provide no access control.
  Inspect or clear one with `src.memory.history("demo")` or
  `src.memory.clear("demo")`. Invalid payloads return 422 and unknown
  well-formed order IDs return 404.
