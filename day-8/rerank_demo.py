"""Class 8 - Part C: what the reranker changes. (Slides: rerank-how, rerank-code)

Run:   python rerank_demo.py
       python rerank_demo.py "My phone is getting really hot and stopped charging"

Stage 1 (fast, rough): hybrid search returns 10 candidates.
Stage 2 (slow, careful): a model reads the question and all 10, scores each, and we keep the top 4.
"""
import sys
import time

from rag_core import all_chunks, hybrid_search, rerank

EXAMPLES = [
    "My phone is getting really hot and stopped charging",
    "Does a TV wall mount cost extra?",
]


def label(id_: str) -> str:
    c = all_chunks()[id_]
    return f"{c['source']} > {c['section']}"


def show(question: str):
    print("=" * 90)
    print(f"Q: {question}\n")
    candidates = hybrid_search(question, 10)
    print("Stage 1 - hybrid search, top 10:")
    for i, c in enumerate(candidates, 1):
        print(f"  {i:>2}. {label(c)}")
    start = time.time()
    top = rerank(question, candidates, top=4)
    print(f"\nStage 2 - after reranking ({time.time() - start:.1f}s), top 4 sent to the model:")
    for i, c in enumerate(top, 1):
        was = candidates.index(c) + 1
        move = "" if was == i else f"   (was #{was})"
        print(f"  {i}. {label(c)}{move}")
    print()


def main():
    for q in ([" ".join(sys.argv[1:])] if len(sys.argv) > 1 else EXAMPLES):
        show(q)


if __name__ == "__main__":
    main()
