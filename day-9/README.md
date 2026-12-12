# Class 9: Query rewriting, tool use and text-to-SQL

The support assistant stops only reading documents. It looks up orders, checks the return
policy in code, raises refund requests for a human to approve, and staff can ask data
questions in plain English.

## Setup
```
pip install -r requirements.txt
python create_db.py      # orders.db: 10 customers, 46 orders, refunds (dates relative to today)
python ingest.py         # the help documents from Class 8
```
Run `python create_db.py` again any time to reset the orders (the assistant adds refund requests).

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| messy-queries, rewrite-code | `python query_rewrite.py` | messy messages -> clean search queries; rank before vs after |
| tool-schema | `python tools.py` | the tools work on their own, without any model |
| tool-loop, loop-code | `python tool_loop.py` | one tool, every step of the loop printed |
| **Lab A** | `python tool_loop.py "..."` | try orders that exist, don't exist, and no order ID |
| tool-design | `python bad_tools.py` | the same functions, badly named and described |
| **Lab B** | edit `BAD_TOOLS` in `bad_tools.py` | fix one description at a time |
| sql-code | `python text_to_sql.py` | data questions -> checked SQL -> answer; two blocked |
| assistant-v7 | `python assistant.py` | all tools in one loop, 5 example tickets |

## Files
- `create_db.py`: builds orders.db (the demo orders are listed at the top)
- `tools.py`: get_order, check_return_eligibility, get_refund_status, search_help_docs (read) and request_refund (action, needs human approval), plus their descriptions for the model
- `tool_loop.py`, `assistant.py`: the tool loop, simple and full
- `bad_tools.py`: tool design, the wrong way
- `text_to_sql.py`: read-only, SELECT-only, no personal data, row and time limits
- `query_rewrite.py`: rewriting messy and follow-up questions before search
- `rag_core.py`, `ingest.py`, `docs/`: retrieval from Class 8
