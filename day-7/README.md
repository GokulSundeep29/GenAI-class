# Class 7: RAG I - answer from your own documents

The support assistant stops guessing. It finds the right section of our help documents
(`docs/`), answers only from it, cites it, and says so when the answer isn't there.

## Setup
```
pip install -r requirements.txt
python ingest.py              # chunks the 5 documents, embeds them, stores them in chroma_db/
```
Uses the same `.env` (OPENAI_API_KEY) as earlier classes.

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| hallucinate | `python no_rag.py` | the same 3 questions without and with our documents |
| two-pipelines | `python ingest.py` | docs -> chunks -> embeddings -> Chroma |
| rag-code, citations | `python rag.py` / `python rag.py --show "..."` | retrieve -> augment -> generate, with sources |
| **Lab A** | `python rag.py "your question"` | answerable, unanswerable, and trying to make it guess |
| strategies, chunk-code | `python chunking.py` | 3 chunking strategies on one document (no API calls) |
| **Lab B** | `python ingest.py --whole`, `python ingest.py 30 5`, `python ingest.py` | chunk size changes the answers; re-run `rag.py` each time |
| support-reply | `python support_reply.py` | support assistant v6: a grounded reply with sources, or "needs human" |
| check | `python check_answers.py` | right document cited, and "not found" when it should be |
| rag-app | `streamlit run rag_app.py` | a help-centre chat with sources (take-home starter) |

## Files
- `docs/`: 5 help documents (returns, delivery, payments, warranty, account)
- `rag_core.py`: chunking, the vector store, retrieve, the RAG prompt and `ask()`
- `chunking.py`: fixed size vs overlap vs by-heading
- `ingest.py`: the ingestion pipeline (re-run after changing documents or chunk size)
- `rag.py`, `no_rag.py`, `support_reply.py`, `check_answers.py`, `rag_app.py`: see the table

`chroma_db/` is created by `ingest.py` and ignored by git. Delete it to start fresh.
