"""Class 12 - A WORKFLOW: our code decides every step. The model only writes the reply.
(Slides: workflow-vs-agent, workflow-code)

Run:   python create_db.py      (once)
       python workflow.py               # the 5 tickets in tickets.py
       python workflow.py "Can I return ORD-55012?"

The fixed path:
  1. code finds order IDs in the message (a regex)
  2. code looks up each order and checks the return policy
  3. ONE model call writes the reply from those facts
Fast, cheap and predictable on the path we planned. Watch what happens off that path.
"""
import json
import re
import sys
import time

from dotenv import load_dotenv
from openai import OpenAI

from tickets import TICKETS
from tools import check_return_eligibility, get_order

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
MODEL = "gpt-5.4-mini"

WRITER = """You are a support agent for an online electronics store in India.
Write a short, friendly reply (at most 5 sentences) to the customer, using ONLY the facts given.
If the facts don't answer something the customer asked, say a colleague will follow up on it.
Sign it "Support Team"."""


def run(ticket: str, verbose: bool = True) -> dict:
    start = time.time()
    # Step 1: code finds the order IDs
    order_ids = sorted(set(re.findall(r"ORD-\d{5}", ticket.upper())))
    if verbose:
        print(f"  step 1: order IDs found by code: {order_ids or 'none'}")
    if not order_ids:
        reply = ("Thanks for contacting us! Please share your order ID (format ORD-12345, on your invoice "
                 "and order email) so we can help. - Support Team")
        return {"reply": reply, "model_calls": 0, "tool_calls": 0, "tokens": 0, "seconds": time.time() - start}

    # Step 2: code runs the SAME two lookups for every order
    facts = {oid: {"order": get_order(oid), "returns": check_return_eligibility(oid)} for oid in order_ids}
    if verbose:
        print(f"  step 2: ran get_order + check_return_eligibility for {len(order_ids)} order(s)")

    # Step 3: one model call writes the reply
    r = client.responses.create(model=MODEL, instructions=WRITER,
                                input=f"Customer message:\n{ticket}\n\nFacts:\n{json.dumps(facts, indent=1)}")
    if verbose:
        print("  step 3: one model call wrote the reply")
    return {"reply": r.output_text, "model_calls": 1, "tool_calls": 2 * len(order_ids),
            "tokens": r.usage.total_tokens, "seconds": time.time() - start}


def main():
    for t in ([" ".join(sys.argv[1:])] if len(sys.argv) > 1 else TICKETS):
        print("=" * 90)
        print(f"TICKET: {t}\n")
        out = run(t)
        print(f"\n{out['reply']}\n")
        print(f"  [{out['model_calls']} model call · {out['tool_calls']} lookups · "
              f"{out['tokens']:,} tokens · {out['seconds']:.1f} s]")


if __name__ == "__main__":
    main()
