"""Class 12 - Workflow vs agent on the same 5 tickets. (Slide: results)

Run:   python create_db.py && python ingest.py      (once)
       python compare.py

Prints a table (calls, tokens, time) and writes both replies for every ticket to
compare_report.md, so you can read them side by side and judge which one actually helped.
Action tools are auto-approved here, so it runs without questions.
"""
from pathlib import Path

import agent
import workflow
from tickets import TICKETS


def main():
    rows, report = [], ["# Workflow vs agent\n"]
    for i, t in enumerate(TICKETS, 1):
        print(f"Ticket {i}: {t[:70]}...")
        w = workflow.run(t, verbose=False)
        a = agent.run(t, approve=lambda name, args: True, verbose=False)
        rows.append((i, w, a))
        report += [f"## Ticket {i}\n", f"> {t}\n", "**Workflow**\n", w["reply"] + "\n",
                   "**Agent**\n", a["reply"] + "\n"]

    print(f"\n{'':4}{'WORKFLOW':^30}|{'AGENT':^38}")
    print(f"{'#':<4}{'model calls':>12}{'tokens':>10}{'secs':>8}|{'model calls':>12}{'tools':>8}{'tokens':>10}{'secs':>8}")
    for i, w, a in rows:
        print(f"{i:<4}{w['model_calls']:>12}{w['tokens']:>10,}{w['seconds']:>8.1f}|"
              f"{a['steps']:>12}{a['tool_calls']:>8}{a['tokens']:>10,}{a['seconds']:>8.1f}")
    Path("compare_report.md").write_text("\n".join(report), encoding="utf-8")
    print("\nBoth replies for each ticket: compare_report.md  (read them: which one actually helped?)")


if __name__ == "__main__":
    main()
