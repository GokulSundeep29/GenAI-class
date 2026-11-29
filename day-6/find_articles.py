"""Class 6 - Lab B: the support assistant finds the right articles for a ticket.

Run:   python find_articles.py

This joins Class 4 and today:
  1. Triage the ticket with Structured Outputs (Class 4) -> a topic
  2. Search the vector store, filtered to that topic (today)
  3. Print the top 3 articles an agent (or, next class, the model) should use

Next class (RAG), step 3 becomes: give these articles to the model and write the reply.
"""
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

from vector_db import build, get_collection, search

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
MODEL = "gpt-5.4-mini"


class Topic(BaseModel):
    # The same categories as the article metadata, so we can filter with them.
    topic: Literal["returns", "billing", "delivery", "account", "technical", "other"]


TICKETS = [
    "Hi, I opened my headphones and the left side has no sound. Can I return them?",
    "I was charged twice for order ORD-88213.",
    "The tracking says delivered but I never got anything.",
    "I keep getting E-401 when I try to pay.",
    "How do I switch on 2-step login?",
]


def classify(ticket: str) -> str:
    r = client.responses.parse(
        model=MODEL,
        instructions="Pick the help-centre topic for this customer ticket. "
                     "returns = returns, refunds, exchanges; billing = payments, invoices, EMI; "
                     "delivery = shipping, tracking, cancelling; account = login, settings; "
                     "technical = a product or the app not working; other = anything else.",
        input=ticket,
        text_format=Topic,
    )
    return r.output_parsed.topic if r.output_parsed else "other"


def main():
    collection = get_collection()
    build(collection)
    for ticket in TICKETS:
        topic = classify(ticket)
        print(f"\nTicket: {ticket}\nTopic:  {topic}")
        hits = search(collection, ticket, category=topic)
        if not hits:                                   # nothing in that topic? search everything
            hits = search(collection, ticket)
        for id_, title, cat, dist in hits:
            print(f"  {id_}  {title:<45} distance: {dist:.3f}")

    # Lab B, step 2: try one ticket WITHOUT the filter. Did the top 3 change? Which is better?
    # Lab B, step 3: what goes wrong if triage picks the WRONG topic? Try forcing one.


if __name__ == "__main__":
    main()
