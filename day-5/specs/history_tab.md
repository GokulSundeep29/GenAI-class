# Spec: History tab

## Role
You are editing a Streamlit app in this folder (day-5).

## Task
Add a "History" tab that lists approved and rejected replies.

## Context
app.py appends rows to approvals.csv with columns:
time, decision, category, priority, reply.
The current screen should move into a "Desk" tab.

## Rules
- Only change app.py. Don't touch assistant.py.
- Use st.tabs and st.dataframe (pandas is installed).
- If approvals.csv is missing, show "No history yet".
- No new packages.

## Done when
- A filter by category works.
- A filter by decision (approved / rejected) works.
- The app still runs with an empty or missing CSV.
