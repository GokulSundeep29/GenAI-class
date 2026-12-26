# Class 12: From workflows to agents

The Class 9 assistant was already a small agent: the model chose which tool to call next, in a loop.
Today we compare it with a fixed **workflow** (our code decides every step) on the same 5 tickets,
and add the guardrails an agent needs: a step limit, a repeat check, human approval and a trace.

## Setup
```
pip install -r requirements.txt
python create_db.py      # orders.db (dates relative to today). Run again any time to reset.
python ingest.py         # the help documents, for search_help_docs
```

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| workflow-code | `python workflow.py` | code decides the steps; one model call writes the reply |
| agent-loop, agent-trace | `python agent.py` | the model decides the steps; every step printed |
| **Lab A** | `python agent.py`, then `--max-steps 1` | read the traces; what happens when the budget is too small |
| results | `python compare.py` | both on the same 5 tickets: calls, tokens, time, and `compare_report.md` |
| approval | `python agent.py "The laptop in ORD-77120 arrived with a cracked screen."` | the agent stops and asks you before an action |
| **Lab B** | edit `tools.py` and `agent.py` | give the agent a new action tool: `cancel_order` |

## Lab B: add cancel_order
`cancel_order()` is already written in `tools.py`, but the model can't see it yet.
1. In `tools.py`, find `# LAB B` and write a `_tool("cancel_order", ...)` description for it.
2. In `agent.py`, add `"cancel_order"` to `ACTION_TOOLS` so a human must approve it.
3. Reset and test:
```
python create_db.py
python agent.py "Please cancel ORD-93007, I ordered it by mistake."      # processing: can cancel
python agent.py "Cancel ORD-90111 please, I don't want it any more."    # shipped: code refuses
```

## Files
- `tickets.py`: the 5 tickets, easy to messy
- `workflow.py`: the fixed path (regex for order IDs, the same two lookups, one model call)
- `agent.py`: the loop with 4 guardrails (max steps, repeat check, approval for actions, trace)
- `compare.py`: workflow vs agent, side by side
- `tools.py`: Class 9 tools + `find_orders_by_email`, `escalate_to_human`, and `cancel_order` (Lab B)
- `create_db.py`, `rag_core.py`, `ingest.py`, `docs/`: from Class 9
