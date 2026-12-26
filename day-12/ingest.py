"""Class 8 - Build the vector store from docs/ (same pipeline as Class 7, now 7 documents).

Run:   python ingest.py

The keyword (BM25) index needs no separate step: rag_core builds it in memory
from the same chunks, in a fraction of a second, the first time it's needed.
"""
import chromadb

from rag_core import COLLECTION, DB_PATH, embed, get_collection, load_chunks


def main():
    chunks = load_chunks()
    db = chromadb.PersistentClient(path=DB_PATH)
    try:
        db.delete_collection(COLLECTION)
    except Exception:
        pass
    col = get_collection()
    texts = [c["text"] for c in chunks]
    col.add(ids=[c["id"] for c in chunks], documents=texts, embeddings=embed(texts),
            metadatas=[{"source": c["source"], "section": c["section"]} for c in chunks])
    print(f"Stored {col.count()} chunks from {len({c['source'] for c in chunks})} documents in chroma_db/")


if __name__ == "__main__":
    main()
