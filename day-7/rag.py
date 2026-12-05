"""Class 7 - Part A: Ask the help centre. Retrieve -> Augment -> Generate. (Slides: rag-code, citations)

Run:   python ingest.py                                    (once)
       python rag.py                                       # example questions
       python rag.py "Can I return opened earbuds?"        # your own question
       python rag.py --show "Can I return opened earbuds?" # also print the chunks it retrieved
"""
import sys

from rag_core import ask

EXAMPLES = [
    "How long do refunds take to reach my card?",
    "Can I return earbuds after opening them?",
    "Do you deliver to Singapore?",
    "Do you have a physical store in Chennai?",          # not in the documents -> should say so
]


def show(question: str, verbose: bool = False):
    answer, hits = ask(question)
    print("=" * 80)
    print(f"Q: {question}")
    if verbose:
        print("\nRetrieved chunks:")
        for h in hits:
            print(f"  {h['id']:<28} similarity {h['similarity']:.2f}  [{h['section']}]")
    print(f"\n{'ANSWER' if answer.found else 'NOT FOUND'}: {answer.answer}")
    for s in answer.sources:
        hit = next(h for h in hits if h["id"] == s)
        print(f"  [source] {s}  ({hit['section']})")
    print()


def main():
    args = sys.argv[1:]
    verbose = "--show" in args
    args = [a for a in args if a != "--show"]
    for q in ([" ".join(args)] if args else EXAMPLES):
        show(q, verbose)


if __name__ == "__main__":
    main()
