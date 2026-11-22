"""Class 3 - Technique 6: Ask for a format your code can use. (Assistant v2)

Run:   python json_extract.py
The assistant now routes tickets. Our routing code needs exact fields, so we
ask for JSON. If the model adds any extra words, json.loads crashes.
"""
import json

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=60, max_retries=1)
MODEL = "gpt-5.4-mini"

SYSTEM = """You are a support ticket router for an online electronics store.
Classify the ticket inside <ticket> tags. Return ONLY JSON in this exact shape:
{"category": "billing" | "technical" | "account" | "other",
 "priority": "low" | "medium" | "high",
 "summary": "one short sentence"}
No explanation, no markdown, no code fences."""

TICKETS = [
    "My new laptop arrived with a cracked screen and I have a client demo tomorrow!",
    "How do I change the delivery address on my profile?",
    "I was charged twice for my headphones order.",
]


def alert_team(data):
    print(f"   -> ALERT sent to the {data['category']} team: {data['summary']}")


for ticket in TICKETS:
    r = client.responses.create(
        model=MODEL, instructions=SYSTEM, input=f"<ticket>{ticket}</ticket>"
    )
    try:
        data = json.loads(r.output_text)
    except json.JSONDecodeError:
        print(f"CRASH could not parse: {r.output_text!r}\n")
        continue
    print(f"OK    {data}")
    print(f"OK    {data['category']}")
    
    # Our code can now act on the answer
    if data.get("priority") == "high":
        alert_team(data)
    print()
