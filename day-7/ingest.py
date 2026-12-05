"""Class 7 - The ingestion pipeline: docs -> chunks -> embeddings -> Chroma. (Slide: two-pipelines)

Run:   python ingest.py                  # default: 120 words per chunk, 20 overlap
       python ingest.py 30 5             # Lab B: small chunks
       python ingest.py --whole          # Lab B: one chunk per document (too big)

Runs OFFLINE (whenever the documents change), not on every question.
It rebuilds the store from scratch each time, so the chunk settings always match.
"""
import sys

from rag_core import embed, load_chunks, reset_collection


def main():
    whole = "--whole" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--whole"]
    max_words = int(args[0]) if len(args) > 0 else 120
    overlap = int(args[1]) if len(args) > 1 else 20

    chunks = load_chunks(max_words, overlap, whole)
    setting = "one chunk per document" if whole else f"max {max_words} words, {overlap} overlap"
    print(f"Chunked {len({c['source'] for c in chunks})} documents into {len(chunks)} chunks ({setting})")

    col = reset_collection()
    texts = [c["text"] for c in chunks]
    col.add(
        ids=[c["id"] for c in chunks],
        documents=texts,
        embeddings=embed(texts),                      # one API call for all chunks
        metadatas=[{"source": c["source"], "section": c["section"]} for c in chunks],
    )
    print(f"Stored {col.count()} chunks in chroma_db/")

    sizes = [len(t.split()) for t in texts]
    print(f"Chunk size in words: min {min(sizes)}, average {sum(sizes) // len(sizes)}, max {max(sizes)}")


if __name__ == "__main__":
    main()
