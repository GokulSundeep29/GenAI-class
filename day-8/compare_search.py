"""Class 8 - Part B: vector vs keyword vs hybrid, side by side. (Slides: codes-fail, bm25, hybrid-rrf)

Run:   python compare_search.py                     # example questions
       python compare_search.py "What does PX-18 mean?"
"""
import sys

from rag_core import all_chunks, hybrid_search, keyword_search, vector_search

EXAMPLES = [
    "My phone shows PX-23 while updating, what should I do?",  # code in a ticket: 20 firmware codes look alike
    "Does the NX6P-256 come with a charger in the box?",         # exact model: 10 phones look alike
    "Can I pay in monthly instalments?",                          # paraphrase: the document says "EMI"
]


def label(id_: str) -> str:
    c = all_chunks()[id_]
    return f"{c['source']} > {c['section']}"


def show(question: str):
    print("=" * 90)
    print(f"Q: {question}")
    for name, fn in [("vector", vector_search), ("keyword", keyword_search), ("hybrid", hybrid_search)]:
        ids = fn(question, 3)
        print(f"  {name:<8} " + ("\n           ".join(f"{i}. {label(x)}" for i, x in enumerate(ids, 1)) or "(nothing)"))
    print()


def main():
    for q in ([" ".join(sys.argv[1:])] if len(sys.argv) > 1 else EXAMPLES):
        show(q)


if __name__ == "__main__":
    main()
