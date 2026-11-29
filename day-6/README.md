# Class 6: Embeddings + vector databases

The support assistant gets a help centre of 50 articles (`help_articles.py`) and learns
to FIND the right one for a ticket. Next class (RAG), it uses that article to write the reply.

## Setup
```
pip install -r requirements.txt
```
Uses the same `.env` (OPENAI_API_KEY) as earlier classes.
Embedding model: `text-embedding-3-small` (1,536 numbers per text, very cheap).

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| embed-code, cosine | `python embed_basics.py` | text -> 1,536 numbers; "money back" vs "refund" |
| search-code | `python search.py` | keyword vs semantic search over 50 articles |
| semantic-fails | `python search.py "E-401"` | exact codes: where keyword search still wins |
| **Lab A** | `search.py` with your own queries | find one query each way: semantic wins, keyword wins |
| chroma-code, filters | `python vector_db.py` | Chroma store, metadata filter, updating one article |
| check | `python check_top3.py` | is the right article in the top 3? (do it as a group) |
| **Lab B** | `python find_articles.py` | triage the ticket -> filtered search -> top 3 articles |

## Files
- `help_articles.py`: 50 help articles with id, title, category, text
- `embed_basics.py`: embeddings + cosine similarity
- `search.py`: semantic search with numpy, plus keyword search for comparison
- `vector_db.py`: the same search in Chroma, with filters and updates
- `check_top3.py`: 6 tickets with the article that should be found
- `find_articles.py`: Class 4 structured triage + today's filtered search

Files created when you run things (ignored by git): `embeddings.npy`, `chroma_db/`.
To start fresh, delete both.
