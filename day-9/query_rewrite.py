"""Class 9 - Opening: query rewriting, the last RAG trick. (Slides: messy-queries, rewrite-code)

Run:   python ingest.py           (once)
       python query_rewrite.py

Real customers don't type search queries. They type stories, slang, half-codes and follow-ups
like "and the normal one?". A small model call turns that into a clean search query first.
For each message we show where the right section ranked, before and after rewriting.
"""
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

from rag_core import retrieve

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
MODEL = "gpt-5.4-mini"


class SearchQuery(BaseModel):
    query: str = Field(description="A short, standalone search query")


REWRITE_SYSTEM = """# Role
You turn customer messages into search queries for an electronics store's help centre.

# Context
Error code families: PX = firmware update, BT = Bluetooth, CH = charging,
W = washing machine, AC = air conditioner. Codes look like PX-23 or BT-07.
Product families: Nova phones (NX), Zentro laptops (ZT), AirBeat earbuds (AB).

# Rules
- Keep exact codes and model numbers. Complete a code if the family is clear (a phone update error 23 -> PX-23).
- Use the conversation history to make follow-ups standalone ("and the normal one?" -> which product?).
- Remove greetings, emotion and story. Keep the actual question.

# Format
One short query, under 12 words."""

# (history, message, right document, right section)
CASES = [
    ([], "hiii so i got my phone last week and its doing some error 23 thing when updating?? pls help",
     "error_codes", "PX-23 Firmware update error"),
    (["Customer: Does the NX6P-256 come with a charger in the box?",
      "Assistant: No, the Nova X6 Pro does not include a charger."],
     "and the normal one?", "products", "Nova X6 phone (model NX6-128)"),
    ([], "ugh. app says delivered. NOTHING at my door. second time this month. what do i even do now",
     "delivery_and_shipping", "Order marked delivered but not received"),
    ([], "hey can i do the emi thing if im paying cash when it comes",
     "payments_and_billing", "EMI"),
    ([], "So I bought a phone for my dad's birthday using the gift card my office gave me at Diwali, "
         "but he already has the same one, so I sent it back on Monday. How do I get my money?",
     "returns_and_refunds", "How refunds are paid"),
]


def rewrite(history: list[str], message: str) -> str:
    convo = "\n".join(history) or "(no earlier messages)"
    r = client.responses.parse(model=MODEL, instructions=REWRITE_SYSTEM, text_format=SearchQuery,
                               input=f"<history>\n{convo}\n</history>\n<message>\n{message}\n</message>")
    return r.output_parsed.query if r.output_parsed else message


def rank_of(query: str, source: str, section: str) -> str:
    hits = retrieve(query, mode="hybrid", k=10)
    rank = next((i for i, h in enumerate(hits, 1) if h["source"] == source and h["section"] == section), None)
    return f"#{rank}" if rank else "not in top 10"


def main():
    for history, message, source, section in CASES:
        print("=" * 90)
        if history:
            print("History: " + " | ".join(history))
        print(f"Message:   {message}")
        new = rewrite(history, message)
        print(f"Rewritten: {new}")
        print(f"Right section ({section}): before {rank_of(message, source, section)}, "
              f"after {rank_of(new, source, section)}\n")


if __name__ == "__main__":
    main()
