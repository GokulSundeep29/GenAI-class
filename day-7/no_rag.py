"""Class 7 - Why RAG? The same questions, without and with our documents. (Slides: hallucinate, rag-idea)

Run:   python ingest.py        (once, if you haven't)
       python no_rag.py

Without RAG the model answers from general knowledge: it sounds confident, but it
doesn't know OUR policy (10-day returns, Rs 10,000 manager review, no price protection).
"""
from rag_core import MODEL, ask, client

QUESTIONS = [
    "How many days do I have to return a phone?",
    "I paid with a gift card. How will I get my refund?",
    "The price dropped two days after I bought it. Can I get the difference back?",
]


def main():
    for q in QUESTIONS:
        print("=" * 80)
        print(f"Q: {q}\n")
        r = client.responses.create(
            model=MODEL,
            instructions="You are a support assistant for an online electronics store in India. "
                         "Answer in at most 3 sentences.",
            input=q,
        )
        print(f"WITHOUT RAG:\n{r.output_text.strip()}\n")
        answer, _ = ask(q)
        print(f"WITH RAG:\n{answer.answer}")
        print(f"Sources: {', '.join(answer.sources) or '(none)'}\n")


if __name__ == "__main__":
    main()
