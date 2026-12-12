"""Class 9 - Part B: the same functions, badly described. (Slides: tool-design, lab-b)

Run:   python bad_tools.py

The model only knows what the NAME, DESCRIPTION and PARAMETERS tell it.
Here they say almost nothing. Watch which tool it picks and what arguments it invents,
then compare with  python assistant.py  which uses the well-described tools in tools.py.

Lab B: fix the descriptions below one at a time and re-run. Which change helped most?
"""
import json

from dotenv import load_dotenv
from openai import OpenAI

from tools import check_return_eligibility, get_order, request_refund

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
MODEL = "gpt-5.4-mini"

BAD_TOOLS = [
    {"type": "function", "name": "lookup", "description": "Gets data.", "strict": False,
     "parameters": {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}},
    {"type": "function", "name": "check", "description": "Checks it.", "strict": False,
     "parameters": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}},
    {"type": "function", "name": "process", "description": "Processes the request.", "strict": False,
     "parameters": {"type": "object", "properties": {"data": {"type": "string"}}, "required": ["data"]}},
]


def run_bad(name: str, args_json: str) -> str:
    args = json.loads(args_json)
    value = next(iter(args.values()), "")
    if name == "lookup":
        r = get_order(value)
    elif name == "check":
        r = check_return_eligibility(value)
    else:                                               # "process" refunds the full order total. Dangerous!
        o = get_order(value)
        r = o if "error" in o else request_refund(o["order_id"], o["total"], "processed by 'process' tool")
    return json.dumps(r) if "error" not in r else "error"      # a useless error message, on purpose


QUESTIONS = [
    "Can I return the earbuds from ORD-66501?",
    "What's the status of order 90111?",                # no "ORD-" prefix
    "I don't like the case colour in ORD-88213, can you look into it?",
]


def main():
    for q in QUESTIONS:
        print("=" * 90)
        print(f"Customer: {q}")
        r = client.responses.create(model=MODEL, input=q, tools=BAD_TOOLS,
                                    instructions="You are a support agent. Use tools when helpful.")
        calls = [o for o in r.output if o.type == "function_call"]
        if not calls:
            print(f"  (no tool used) -> {r.output_text[:200]}")
        for c in calls:
            print(f"  model called: {c.name}({c.arguments})  ->  {run_bad(c.name, c.arguments)[:120]}")
        print()
    print("Questions to ask: Did it pick the right tool? Did it pass a usable order ID?")
    print("Did 'process' get called for something that only needed a look-up?")


if __name__ == "__main__":
    main()
