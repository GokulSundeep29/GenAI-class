"""Class 4 - Part A: Structured Outputs with Pydantic. (Slides: pydantic, parse-code)

Run:   python triage_model.py
       python triage_model.py "My card was charged but the order says unpaid"

Same 12 tickets as Class 3's triage.py, but now the answer comes back as a
TicketTriage object. No json.loads, no KeyError, no "urgent" or "payments".

Lab A step 1: add one field of your own (e.g. language, product, sentiment)
to TicketTriage and run again.
"""
import sys
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

from tickets import SYSTEM, TICKETS

load_dotenv()
client = OpenAI(timeout=60, max_retries=1)
MODEL = "gpt-5.4-mini"


class TicketTriage(BaseModel):
    category: Literal["billing", "technical", "account", "other"]
    priority: Literal["low", "medium", "high"]
    summary: str = Field(description="One sentence, under 20 words")
    needs_human: bool = Field(description="True if angry, legal or unclear")
    # Lab A: add your own field here, for example:
    # language: str = Field(description="Language of the ticket, e.g. English, Hindi")


def triage(ticket: str) -> TicketTriage | None:
    response = client.responses.parse(
        model=MODEL,
        instructions=SYSTEM,                     # the same 5-part system prompt
        input=f"<ticket>\n{ticket}\n</ticket>",
        text_format=TicketTriage,                # the schema
    )
    return response.output_parsed                # a TicketTriage, or None


def send_to_human(ticket: str):
    print("    -> sent to a human (model refused or answer was cut off)")


def alert_team(t: TicketTriage):
    print(f"    -> ALERT: high-priority {t.category} ticket")


def main():
    if len(sys.argv) > 1:
        tests = [(" ".join(sys.argv[1:]), None)]
    else:
        tests = TICKETS
    print(f"Triaging {len(tests)} ticket(s) with {MODEL}\n")

    correct = 0
    for i, (text, expected) in enumerate(tests, 1):
        t = triage(text)
        if t is None:                            # refused or cut off
            print(f"#{i:<2} NO ANSWER")
            send_to_human(text)
            continue
        mark = "" if expected is None else ("PASS " if t.category == expected else "FAIL ")
        correct += t.category == expected
        print(f"{mark}#{i:<2} {t.category:<10} {t.priority:<7} human={t.needs_human!s:<5} {t.summary}")
        if t.priority == "high":                 # autocomplete works: t.priority
            alert_team(t)

    if tests is TICKETS:
        print(f"\nScore: {correct}/{len(TICKETS)}")
        print(f"\nFull object for the last ticket:\n{t.model_dump_json(indent=2) if t else None}")


if __name__ == "__main__":
    main()
