"""Class 8 - Measure retrieval: hit@4 and MRR for every search mode. (Slides: metrics, eval-code, results)

Run:   python eval_retrieval.py                  # all 4 modes (the rerank mode makes 24 model calls)
       python eval_retrieval.py vector hybrid    # only some modes
       python eval_retrieval.py --misses         # also list every question a mode got wrong

hit@4  = in how many questions was a right section in the top 4 we send to the model?
MRR    = mean of 1/rank of the first right section (1st = 1.0, 2nd = 0.5, 4th = 0.25, missed = 0).
         It rewards putting the right section FIRST, not just somewhere in the top 4.
"""
import sys
import time

from eval_set import EVAL_SET
from rag_core import MODES, all_chunks, retrieve

K = 4


def is_right(hit: dict, source: str, sections: list[str]) -> bool:
    return hit["source"] == source and hit["section"] in sections


def evaluate(mode: str, show_misses: bool = False):
    hits_at_k, rr_total, misses = 0, 0.0, []
    start = time.time()
    for question, source, sections in EVAL_SET:
        hits = retrieve(question, mode=mode, k=K)
        rank = next((i for i, h in enumerate(hits, 1) if is_right(h, source, sections)), None)
        if rank:
            hits_at_k += 1
            rr_total += 1 / rank
        else:
            misses.append((question, [f"{h['source']} > {h['section']}" for h in hits[:2]]))
    secs = time.time() - start
    n = len(EVAL_SET)
    print(f"{mode:<15} hit@{K}: {hits_at_k:>2}/{n}   MRR: {rr_total / n:.2f}   {secs / n:.1f}s per question")
    if show_misses:
        for q, got in misses:
            print(f"    MISSED {q!r}\n           top 2 were: {got}")
    return hits_at_k, rr_total / n


def check_store():
    """Stop early if the store is out of date (e.g. docs changed but ingest.py wasn't re-run)."""
    have = {(c["source"], c["section"]) for c in all_chunks().values()}
    missing = [(s, x) for _, s, secs in EVAL_SET for x in secs if (s, x) not in have]
    if missing:
        raise SystemExit(f"{len(missing)} labelled sections are not in chroma_db/, e.g. {missing[0]}.\n"
                         f"The store is out of date: run  python ingest.py  and try again.")


def main():
    check_store()
    args = sys.argv[1:]
    show = "--misses" in args
    modes = [a for a in args if a in MODES] or MODES
    print(f"{len(EVAL_SET)} questions, top {K} chunks per question\n")
    for mode in modes:
        evaluate(mode, show)


if __name__ == "__main__":
    main()
