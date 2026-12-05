# Class 8: RAG II - better retrieval, measured

Most wrong RAG answers are search problems. Today: measure retrieval, add keyword search
(hybrid), and add a reranker - and prove each step helps with numbers.

New documents: `docs/error_codes.md` (67 error codes; PX-10 to PX-29 all look alike) and
`docs/products.md` (26 products; e.g. 10 phones written on one template), on top of Class 7's five.

## Setup
```
pip install -r requirements.txt       # new: rank-bm25
python ingest.py
```

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| eval-set, metrics | `eval_set.py` (read it) | 24 ticket-style questions labelled with the right section |
| baseline | `python eval_retrieval.py vector --misses` | Class 7's search: hit@4, MRR, and what it missed |
| codes-fail, bm25 | `python compare_search.py` | vector vs keyword vs hybrid, top 3 each |
| hybrid-rrf | `python eval_retrieval.py vector keyword hybrid` | hybrid beats both |
| **Lab A** | `compare_search.py "..."` + add 3 questions to `eval_set.py` | find a question for each mode |
| rerank-how | `python rerank_demo.py` | top 10 -> reranker -> top 4, with "(was #7)" moves |
| results | `python eval_retrieval.py` | all 4 modes, plus time per question |
| **Lab B** | `python rag.py --mode vector "..."` vs default | does better search change the ANSWER? |
| app | `streamlit run rag_app.py` | switch modes in the sidebar, see what was retrieved |

## Files
- `rag_core.py`: chunking, vector / keyword / hybrid search, the reranker, `retrieve(mode=...)`, `ask()`
- `eval_set.py`: the labelled questions
- `eval_retrieval.py`: hit@4 and MRR per mode
- `compare_search.py`, `rerank_demo.py`, `rag.py`, `rag_app.py`: see the table

Note: the `hybrid+rerank` mode makes one extra model call per question, so the full
`eval_retrieval.py` run makes 24 extra calls (a few cents with gpt-5.4-mini).
