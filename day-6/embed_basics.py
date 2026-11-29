"""Class 6 - Part A: What is an embedding? (Slides: keyword-fails, embedding, embed-code, cosine)

Run:   python embed_basics.py

1. Turn a few sentences into embeddings (lists of 1,536 numbers).
2. Compare them with cosine similarity: similar meaning -> higher score.
3. Compare with a keyword check: "money back" and "refund" share no words at all.
"""
import re

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
EMBED_MODEL = "text-embedding-3-small"

SENTENCES = [
    "I want my money back",               # the customer's words
    "How do I get a refund?",             # same meaning, different words
    "Refunds go to your original payment method",
    "My parcel has not arrived yet",      # a different topic
    "The app crashes when I open the camera",
]


def embed(texts: list[str]) -> np.ndarray:
    """One API call for many texts. Returns one row of numbers per text."""
    r = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return np.array([d.embedding for d in r.data])


def cosine(a, b) -> float:
    """1.0 = same direction (same meaning), around 0 = unrelated."""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


STOP = {"i", "my", "a", "an", "the", "to", "do", "how", "get", "has", "when", "yet", "not", "go", "your"}


def words(text: str) -> set[str]:
    """Meaningful words only (small words like 'I' and 'the' are ignored)."""
    return set(re.findall(r"[a-z]+", text.lower())) - STOP


def main():
    vectors = embed(SENTENCES)
    print(f"Each sentence became {vectors.shape[1]} numbers.")
    print(f"The first 5 for '{SENTENCES[0]}': {np.round(vectors[0][:5], 4)}\n")

    query = vectors[0]
    print(f"Compared with: '{SENTENCES[0]}'\n")
    print(f"{'sentence':<45} {'shared words':>13} {'cosine':>8}")
    for text, vec in zip(SENTENCES[1:], vectors[1:]):
        shared = words(SENTENCES[0]) & words(text)
        print(f"{text:<45} {len(shared):>13} {cosine(query, vec):>8.3f}")

    print("\nLook at the refund sentences: zero shared words, yet the highest cosine scores.")
    print("Keyword search would never find them. Embeddings compare MEANING, not words.")


if __name__ == "__main__":
    main()
