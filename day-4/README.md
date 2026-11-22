# Class 4: Production-ready AI

Assistant v5: guaranteed output (Part A) + reliable calls (Part B).

## Setup
```
python -m venv .venv
.venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```
Put your key in a `.env` file: `OPENAI_API_KEY=sk-...` (same as Class 3).

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| pydantic, parse-code | `python triage_model.py` | 12 tickets → `TicketTriage` objects, scored |
| nested, rules | `python extract_order.py` | messy emails → `OrderIssue` + business-rule check |
| **Lab A** (25 min) | both files above | add a field, add a tricky email, schema for your project |
| retries → logging | `python reliable.py` | retries, fallback, cache, `calls.csv` |
| batch | `python batch_demo.py` | builds `requests.jsonl` (add `--submit` to really send) |
| **Lab B** (25 min) | `python break_it.py` | 4 failure tests, then open `calls.csv` |

## Files
- `tickets.py`: the 5-part system prompt and the 12-ticket test set (from Class 3)
- `triage_model.py`: Pydantic model + `client.responses.parse(..., text_format=...)`
- `extract_order.py`: nested models, `str | None`, `check()` business rules
- `reliable.py`: timeout, retry with backoff, fallback model, human default, cache, logging
- `break_it.py`: breaks `reliable.py` on purpose
- `batch_demo.py`: Batch API demo
- `policy.txt`: the store policy from Class 3

Before class: update the `PRICES` table at the top of `reliable.py` from OpenAI's pricing page (the values there are placeholders).
