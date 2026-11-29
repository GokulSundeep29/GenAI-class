"""Class 6 - Part A: Semantic search over 50 help articles. (Slides: search-recipe, search-code, semantic-fails)

Run:   python search.py                               # a few example tickets
       python search.py "I want my money back"        # your own query

Recipe:
  1. Embed every article ONCE and save the numbers (embeddings.npy) - re-running is free.
  2. Embed the customer's question.
  3. Compare the question with every article (cosine similarity).
  4. Return the top 3.
Keyword search is shown next to it, so you can see where each one wins.
"""
import re
import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from help_articles import ARTICLES

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
EMBED_MODEL = "text-embedding-3-small"
CACHE = Path(__file__).with_name("embeddings.npy")

EXAMPLES = [
    "I want my money back",                          # semantic wins: no shared words with "refund"
    "my parcel never showed up but it says delivered",
    "can't get into my account",
    "E-401",                                         # an exact code: watch keyword search here
]


def article_text(a: dict) -> str:
    return f"{a['title']}. {a['text']}"


def embed(texts: list[str]) -> np.ndarray:
    r = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return np.array([d.embedding for d in r.data])


def load_article_vectors() -> np.ndarray:
    """Embed all 50 articles once (one API call), then reuse the saved file."""
    if CACHE.exists():
        vectors = np.load(CACHE)
        if len(vectors) == len(ARTICLES):
            return vectors
    print(f"Embedding {len(ARTICLES)} articles (one call, costs a fraction of a cent)...")
    vectors = embed([article_text(a) for a in ARTICLES])
    np.save(CACHE, vectors)
    return vectors


def semantic_search(query: str, vectors: np.ndarray, k: int = 3):
    q = embed([query])[0]
    # cosine similarity with every article at once
    scores = vectors @ q / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(q))
    best = np.argsort(scores)[::-1][:k]
    return [(ARTICLES[i], float(scores[i])) for i in best]


def keyword_search(query: str, k: int = 3):
    """Count words shared between the query and the article. Old-school, but exact."""
    q_words = set(re.findall(r"[a-z0-9-]+", query.lower())) - {"i", "my", "the", "a", "to", "it", "is"}
    scored = []
    for a in ARTICLES:
        a_words = set(re.findall(r"[a-z0-9-]+", article_text(a).lower()))
        scored.append((a, len(q_words & a_words)))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [(a, s) for a, s in scored[:k] if s > 0]


def show(query: str, vectors: np.ndarray):
    print(f"\nQuery: {query!r}")
    print("  Keyword search:")
    results = keyword_search(query)
    if not results:
        print("    (nothing - no shared words)")
    for a, s in results:
        print(f"    {a['id']}  {a['title']:<45} shared words: {s}")
    print("  Semantic search:")
    for a, s in semantic_search(query, vectors):
        print(f"    {a['id']}  {a['title']:<45} cosine: {s:.3f}")


def main():
    vectors = load_article_vectors()
    queries = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else EXAMPLES
    for q in queries:
        show(q, vectors)


if __name__ == "__main__":
    main()
