"""Class 8 - Ask the help centre, choosing the search mode.

Run:   python rag.py "What is the warranty on the ZT14P-i7?"                 # hybrid+rerank (default)
       python rag.py --mode vector "What is the warranty on the ZT14P-i7?"   # compare with Class 7's search

Watch for: vector-only search sends the ZT14-i5 section, and the answer says 1 year (wrong model).
"""
import sys

from rag_core import MODES, ask


def main():
    args = sys.argv[1:]
    mode = "hybrid+rerank"
    if "--mode" in args:
        i = args.index("--mode")
        mode = args[i + 1]
        args = args[:i] + args[i + 2:]
    if mode not in MODES:
        raise SystemExit(f"--mode must be one of {MODES}")
    question = " ".join(args) or "What is the warranty on the ZT14P-i7?"

    answer, hits = ask(question, mode=mode)
    print(f"Mode: {mode}\nQ: {question}\n\nSent to the model:")
    for h in hits:
        print(f"  {h['id']:<26} {h['section']}")
    print(f"\n{'ANSWER' if answer.found else 'NOT FOUND'}: {answer.answer}")
    for s in answer.sources:
        print(f"  [source] {s}")


if __name__ == "__main__":
    main()
