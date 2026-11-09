# Class 3: Prompt Engineering, code

Today we build one **customer support assistant** for an online electronics store.
Every script is one step in its evolution.

Setup (same as before): `pip install -r requirements.txt`, and a `.env` file with `OPENAI_API_KEY=...`

| Slide | File | Assistant | What it does |
| --- | --- | --- | --- |
| 10 | `templates.py` | v1 | Reply emails: fixed system prompt, changing customer details |
| 13 | `json_extract.py` | v2 | Routes tickets as JSON so code can act on them |
| 14 | `reasoning.py` | v3 | Refund calculation: quick vs step by step vs reasoning model |
| 15 | `grounding.py` | v3 | Return policy question, without and with the real policy |
| 17 | `chain.py` | v4 | The full assistant: classify -> check policy -> write reply |
| 21 | `triage.py` | | Lab 2: scores a prompt file against 12 test tickets |
| 22-23 | `injection.py` | | Lab 3: attacks a prompt with injection tickets |

`policy.txt` is the store's return policy, used by `grounding.py` and `chain.py`.

Lab 2:

```
python triage.py prompts/v1.txt
python triage.py prompts/v2.txt
```

Never overwrite a prompt file. Each version gets its own file so you can compare scores.

Lab 3:

```
python injection.py prompts/v3.txt
```
