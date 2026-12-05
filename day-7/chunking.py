"""Class 7 - Part B: Three ways to chunk the same document. (Slides: why-chunk, strategies)

Run:   python chunking.py
       python chunking.py 60 10        # max_words=60, overlap=10 for the heading strategy

No API calls: this is pure Python, so run it as often as you like.
"""
import sys

from rag_core import DOCS_DIR, chunk_markdown

DOC = DOCS_DIR / "returns_and_refunds.md"


def fixed_size(text: str, size: int = 400) -> list[str]:
    """Cut every `size` characters. Simple, but cuts words and sentences in half."""
    return [text[i:i + size] for i in range(0, len(text), size)]


def fixed_with_overlap(text: str, size: int = 400, overlap: int = 80) -> list[str]:
    """Same, but each chunk repeats the last `overlap` characters of the previous one,
    so a sentence cut at the edge still appears whole in at least one chunk."""
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step)]


def show(name: str, chunks: list[str], n: int = 2):
    print("=" * 80)
    print(f"{name}: {len(chunks)} chunks")
    for c in chunks[:n]:
        print("-" * 40)
        print(c.strip())
    print()


def main():
    text = DOC.read_text(encoding="utf-8")
    max_words = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    overlap = int(sys.argv[2]) if len(sys.argv) > 2 else 20

    print(f"Document: {DOC.name}, {len(text.split())} words\n")
    show("1. Fixed size (400 characters)", fixed_size(text))
    show("2. Fixed size + overlap (400 chars, 80 overlap)", fixed_with_overlap(text))

    by_heading = chunk_markdown(text, DOC.stem, max_words, overlap)
    show(f"3. By heading (max {max_words} words, {overlap} overlap) - what ingest.py uses",
         [f"[{c['id']}]\n{c['text']}" for c in by_heading], n=3)

    print("Look at chunk 1 of strategies 1 and 2: where does it stop?")
    print("Strategy 3 keeps each section whole and starts every chunk with its heading.")


if __name__ == "__main__":
    main()
