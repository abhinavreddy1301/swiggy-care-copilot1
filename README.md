# Swiggy Care Copilot

## Overview

This local academic prototype helps a care team identify likely refund requests at
delivery, classify support tickets and quote a synthetic handbook with source IDs.
The router can check delay credits, report risk and recall a conversation. It
cannot approve payments, issue refunds or access Swiggy. All data is synthetic.
There is no affiliation with Swiggy.

## Setup

Use a short checkout path and 64-bit Python 3.12. From the repository root
in Windows PowerShell, run the following commands. On Linux x86-64, substitute
`python3.12 -m venv .venv` and `source .venv/bin/activate` for the first two lines.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -v
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

The first install downloads CPU packages and a pinned wheel containing
sentence-transformers/all-MiniLM-L6-v2. Inference and Swagger assets work
offline without keys. Only load trusted model artifacts. Keep one local server
process. Open Swagger by entering `127.0.0.1:8765/docs` in your browser.
Use **Try it out**, paste a request, then **Execute**. Stop with Ctrl+C.

| Route | Request | Result |
|---|---|---|
| GET /health | None | Status, v2 and loaded record counts |
| POST /predict-risk | One cleaned order including customer_id, excluding refund_requested | Probability, threshold and flag |
| POST /triage | {"ticket_text":"My app keeps crashing."} | Category and confidence |
| POST /ask | {"session_id":"demo","message":"My order ORD000266 was very late."} | Cited answer and tool trace |

Send `{"session_id":"demo","message":"Will I get any compensation for it?"}`
to /ask next. The stored order has a 104-minute delay and qualifies for INR 100
under P01. See docs/api_log.md for complete JSON, validation errors and timings.
Use synthetic inputs only. A restart clears all in-process sessions.

## How to reproduce

The committed outputs support the quick start. For a full rebuild, use a fresh
copy, install the dependencies above and run these commands in order from the
root. The first command recreates raw inputs with the unchanged generator
(seed 2604). Skip it to keep existing raw files. Training and splits use seed 42.
Stop any previous instance before reloading artifacts.

```powershell
python src/generate_data.py
python -m src.data
python -m src.eda
python -m src.features
python -m src.segments
python -m src.train
python -m src.text
python -m src.rag
python -m src.retrieval_eval
python -m src.examples
python -m pytest -v
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

With the fresh server running, activate the same environment in a second
terminal and run `python -m src.benchmark`. Record the pytest result lines in docs/test_results.md. The benchmark writes real HTTP and batch
measurements. Timing and training date vary. Small floating-point differences
are possible across platforms. When changing data, review the cost table
against RISK_THRESHOLD in src/predict.py and refresh the summary below.

## Repository layout

| Part | Reusable code | Evidence |
|---|---|---|
| A | src/generate_data.py, data.py, eda.py, features.py | data/raw and data/processed, docs/data_audit.md and docs/eda_findings.md |
| B | src/segments.py, train.py, diagnostics.py, predict.py | models/model_registry.md, evaluation.csv, costs.csv, fairness.csv, importance.csv and docs/modelling_report.md |
| C | src/text.py and encoder.py | models/ticket_tfidf_v1.pkl, ticket_mlp_v1.pt, ticket_scores.csv and docs/text_report.md |
| D | src/rag.py, llm.py, retrieval_eval.py, queries.tsv and prompts/system_prompt.md | data/processed/policies.json, retrieval_scores.csv and docs/rag_report.md |
| E | src/tools.py, memory.py, agent.py, examples.py, dialogue.txt and scenarios.txt | docs/agent_report.md |
| F | app.py, src/benchmark.py and tests/ | docs/api_log.md and this model card |

The notebooks directory is optional. All analysis runs from Python modules.

## Versions used

Verified with Python 3.12.14 on Linux x86-64, NumPy 2.3.5, pandas 2.2.3,
scikit-learn 1.8.0, XGBoost 3.1.2, PyTorch 2.8.0 CPU, sentence-transformers
5.1.2, FastAPI 0.121.3 and Uvicorn 0.38.0. See requirements.txt for all
direct pins. Raw orders measured 4,080 × 21, including 80 duplicates.
The 4,000 unique orders cover 1,048 customers and 427 requests. There are
900 tickets and 12 handbook policies.

## Results summary

| Evaluation | Metric | Result |
|---|---|---|
| B · Logistic regression v2 | Five-fold training ROC AUC, mean ± SD | 0.770985 ± 0.023440 |
| B · Logistic regression v2 | Test ROC AUC | 0.795886 |
| B · Logistic regression v2 at 0.50 | Precision / recall / F1 | 0.904762 / 0.223529 / 0.358491 |
| B · Serving at 0.20 | Precision / recall / F1 / test cost | 0.36458 / 0.41176 / 0.38674 / INR 6,915 |
| C · TF-IDF logistic regression | Macro-F1 | 0.926619 |
| C · MiniLM + PyTorch MLP | Macro-F1 | 0.966315 |
| D · Section vectors | Hit@1 / hit@3 | 10/12 (83.33%) / 11/12 (91.67%) |
| D · 200-character vectors | Hit@1 / hit@3 | 10/12 (83.33%) / 11/12 (91.67%) |
| D · Keyword | Hit@1 / hit@3 | 5/12 (41.67%) / 8/12 (66.67%) |

## Model card

**Intended use.** Prioritize human follow-up on delivered synthetic orders
with known customers. Actual delivery time is needed. The predicted event is
a request, which cannot establish entitlement. Both v1 and v2 select logistic
regression because the best untuned candidate also won across the tuned pool.
At 0.20 the model flagged 35 of 85 requests and 61 other orders on test.
See Results summary for metrics across the three tasks.

**Fairness.** Test alert shares were 10.57% Metro and 17.47% Tier-2. Recall
was 40.30% and 44.44% respectively. Precision was 40.30% and 27.59%.
Alert share, precision and false positive rate gaps exceed the illustrative
five-point tolerance. Only 18 Tier-2 orders were positive. Investigate calibration
and validate on larger groups before use.

**Limitations.** Cleaning and unsupervised clustering use the complete dataset.
Customers can recur across splits. Threshold cost and classifier routing use
the mandated test comparisons, so independent validation is needed. Template
reuse can inflate F1. Section retrieval missed the top policy twice. The mock
quotes the first source and cannot verify that the source answers the question.
The local API has no login or session expiry. Session IDs are not access controls.

**Human oversight.** High-risk orders must be reviewed by a person before
any rejection. Route uncertain or conflicting evidence to a human. The tool
only computes the handbook amount and never moves money.

## Monitoring and retraining

These are proposed review triggers for a future validated system. Each trigger
starts a retraining experiment after confirming data quality. Require human
approval, cross-validation and a fresh holdout before replacing any model.

| Weekly signal | Trigger | Response |
|---|---|---|
| Refund rate | Absolute shift over 3 percentage points from 10.675% for two weeks | Refresh risk labels and refit |
| Delivery delays | Median shifts by over 5 minutes from the training median for two weeks | Audit ETA timestamps and retrain risk pipeline |
| Ticket mix | Any category shifts over 10 percentage points from its training share | Relabel recent tickets and retrain both classifiers |
| Tier recall gap | Above 5 percentage points with at least 100 positives per tier | Test reweighting and rerun fairness checks |

Rebuild policy vectors and check P01 tool thresholds whenever the handbook changes.

## Versioning

This submission includes every required dataset and model in Git alongside
source, prompts, fixtures, tests, dependency pins and Markdown. At larger scale,
keep code, metadata, manifests and checksums in Git and version immutable raw
and derived data, vector indexes and binary models with DVC. Link each run to
the data hash, code commit, split seed, environment, threshold and fitted scaler.
Code alone cannot recover changed labels, customer assignments or the training
distribution behind an earlier model.

## Responsible AI checklist

| Check | Status | Evidence or limitation |
|---|---|---|
| Data representativeness | Not met | Simulation only. No real-world population validation. |
| Missing data and outliers handled | Met | docs/data_audit.md records imputations and 410 IQR flags. |
| Bias evaluated on all groups | Not met | Both required city tiers evaluated in docs/modelling_report.md. Other groups and intersections remain untested. |
| Stability under cross-validation | Met | Five-fold means, deviations and training gaps in docs/modelling_report.md. |
| Explainability | Met | Forest importance and logistic regularization in docs/modelling_report.md, tool traces in docs/api_log.md. |
| Privacy | Met for synthetic use | Local synthetic data only, session separation in tests/test_api.py. Never enter personal data. |
| Human oversight for high-risk decisions | Met | Model card review rule and read-only src/tools.py. |
| Continuous monitoring | Not met | Triggers are documented above. No live monitoring is deployed. |
