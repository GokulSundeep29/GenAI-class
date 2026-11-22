# Class 5: Building AI apps

The Support Desk: paste a ticket → triage → policy-grounded reply, streamed → a human approves.

## Setup
```
python -m venv .venv
.venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```
Put your key in a `.env` file in this folder: `OPENAI_API_KEY=sk-...`

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| st-code | `streamlit run step1_hello.py` | input, button, output in 10 lines |
| state | `streamlit run step2_state.py` | the forgotten-variable bug, then session_state |
| stream-code | `python assistant.py` | triage + streamed reply in the terminal, time to first token |
| app-map | `streamlit run app.py` | the full Support Desk starter |
| **Lab C** (45 min) | `app.py` | step 2: three `# TODO (Lab C)` blocks · step 3: `specs/history_tab.md` with a coding agent |
| takehome | `project1_spec_template.md` | the Project 1 one-page spec |

## Files
- `app.py`: the screen (Streamlit). Draws only.
- `assistant.py`: the AI work: `triage()` (Class 4 v5) and `stream_reply()`.
- `tickets.py`: sample tickets for the sidebar (two are tricky).
- `policy.txt`: the store policy from Class 3.
- `specs/history_tab.md`: an example spec for a coding agent.
- `project1_spec_template.md`: take-home template.
- `solutions/app_finished.py`: instructor solution. **Remove before sharing with students.**
