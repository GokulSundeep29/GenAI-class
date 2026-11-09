"""Class 3 - Technique 4: Prompt templates.

Run:   python templates.py

The system prompt holds the parts that never change (Role, Task, Rules, Format).
The user input is a template: only the Context changes for each customer,
and it's wrapped in tags because it's data.
"""
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=60, max_retries=1)
MODEL = "gpt-5.4-mini"

SYSTEM = """You are a support agent for an online electronics store.
Write a reply email to the customer.
Apologise once. Never promise a refund.
Keep it under 100 words.
Return a subject line, then the body."""
# Role:   "You are a support agent for an online electronics store."
# Task:   "Write a reply email to the customer."
# Rules:  "Apologise once. Never promise a refund. Keep it under 100 words."
# Format: "Return a subject line, then the body."


def delay_email(name, order, days, reason):
    # Context: the only part that changes per call
    user = f"""<customer>{name}</customer>
<order>#{order}, {days} days late, reason: {reason}</order>"""
    r = client.responses.create(model=MODEL, instructions=SYSTEM, input=user)
    return r.output_text


print(delay_email("Priya", 4521, 3, "courier issue"))
print("\n" + "-" * 40 + "\n")
print(delay_email("Arjun", 7788, 1, "warehouse stock delay"))
