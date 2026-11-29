"""Class 6 - Part B: A real vector database with Chroma. (Slides: vector-db, chroma-code, filters)

Run:   python vector_db.py                                   # build the store, run example searches
       python vector_db.py "I want my money back"            # search everything
       python vector_db.py "I want my money back" returns    # search only one category

What changes from search.py:
  - The vectors are saved in a database folder (chroma_db/), not a .npy file.
  - Each article keeps metadata (category, title), so we can FILTER before searching.
  - Adding or updating one article doesn't mean re-embedding all 50.
"""
import sys
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI

from help_articles import ARTICLES

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
EMBED_MODEL = "text-embedding-3-small"
DB_PATH = str(Path(__file__).with_name("chroma_db"))


def embed(texts: list[str]) -> list[list[float]]:
    r = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in r.data]


def get_collection():
    db = chromadb.PersistentClient(path=DB_PATH)          # saved on disk, survives restarts
    return db.get_or_create_collection(name="help_articles")


def build(collection):
    """Add the articles we don't have yet. Re-running costs nothing."""
    have = set(collection.get()["ids"])
    new = [a for a in ARTICLES if a["id"] not in have]
    if not new:
        print(f"Store already has {collection.count()} articles.")
        return
    texts = [f"{a['title']}. {a['text']}" for a in new]
    collection.add(
        ids=[a["id"] for a in new],
        documents=texts,
        embeddings=embed(texts),                          # we embed with OpenAI ourselves
        metadatas=[{"category": a["category"], "title": a["title"]} for a in new],
    )
    print(f"Added {len(new)} articles. Store now has {collection.count()}.")


def search(collection, query: str, category: str | None = None, k: int = 3):
    results = collection.query(
        query_embeddings=embed([query]),
        n_results=k,
        where={"category": category} if category else None,   # metadata filter
    )
    hits = []
    for id_, meta, dist in zip(results["ids"][0], results["metadatas"][0], results["distances"][0]):
        hits.append((id_, meta["title"], meta["category"], dist))
    return hits


def show(collection, query, category=None):
    label = f" (only {category})" if category else ""
    print(f"\nQuery: {query!r}{label}")
    for id_, title, cat, dist in search(collection, query, category):
        # Chroma returns a DISTANCE: smaller = closer. (Opposite of cosine similarity.)
        print(f"  {id_}  {title:<45} [{cat}]  distance: {dist:.3f}")


def main():
    collection = get_collection()
    build(collection)

    if len(sys.argv) > 1:
        query = sys.argv[1]
        category = sys.argv[2] if len(sys.argv) > 2 else None
        show(collection, query, category)
        return

    show(collection, "I want my money back")
    show(collection, "I want my money back", category="returns")
    show(collection, "it says delivered but nothing came")

    # Updating one article: re-embed just that one. (upsert = update or insert)
    print("\nUpdating article D02 (late delivery policy changed)...")
    new_text = ("Late delivery compensation. If your order arrives more than 3 days late, "
                "you get free shipping on your next order and a Rs 100 coupon.")
    collection.upsert(ids=["D02"], documents=[new_text], embeddings=embed([new_text]),
                      metadatas=[{"category": "delivery", "title": "Late delivery compensation"}])
    print("Done: one article re-embedded, the other 49 untouched.")
    print(collection.get(ids=["D02"])["documents"][0])


if __name__ == "__main__":
    main()
