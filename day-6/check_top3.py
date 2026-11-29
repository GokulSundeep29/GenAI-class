"""Class 6 - A quick check: does the right article come up in the top 3? (Slide: check)

Run:   python check_top3.py

Not a full test suite - just 6 tickets we already know the answer to.
Do it together as a group. If the right article isn't in the top 3,
next class's RAG reply will be built on the wrong article.
"""
from search import load_article_vectors, semantic_search

# (ticket, the article id that should be found)
CHECKS = [
    ("I want my money back", "A02"),
    ("my phone won't charge", "T02"),
    ("it says delivered but nothing came", "D03"),
    ("locked out after typing my password wrong", "C05"),
    ("can I pay in instalments", "B04"),
    ("PX-17", "T03"),                       # an exact code - the hard one
]


def main():
    vectors = load_article_vectors()
    found = 0
    for ticket, expected in CHECKS:
        top3 = [a["id"] for a, _ in semantic_search(ticket, vectors)]
        ok = expected in top3
        found += ok
        print(f"{'FOUND ' if ok else 'MISSED'}  {ticket!r:<45} expected {expected}, top 3: {top3}")
    print(f"\nFound {found}/{len(CHECKS)} in the top 3.")


if __name__ == "__main__":
    main()
