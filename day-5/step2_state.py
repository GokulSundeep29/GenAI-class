"""Class 5 - session_state: memory between clicks. (Slide: state)

Run:   streamlit run step2_state.py

Demo the bug first: set USE_STATE = False, triage a ticket, then click Approve.
The result disappears, because the click re-ran the script and the button
"Triage" is no longer pressed. Then set USE_STATE = True and try again.
"""
import streamlit as st

from assistant import triage

USE_STATE = True

st.title("Support Desk")
ticket = st.text_area("Customer ticket")

if "history" not in st.session_state:
    st.session_state.history = []

if not USE_STATE:
    # ---- The buggy version ----
    if st.button("Triage") and ticket:
        t = triage(ticket)
        st.write(t.category, t.priority)
        if st.button("Approve"):          # clicking this re-runs the script...
            st.success("Sent")            # ...and we never get here
else:
    # ---- The fixed version ----
    if st.button("Triage") and ticket:
        st.session_state.result = triage(ticket)

    if "result" in st.session_state:
        t = st.session_state.result
        st.write(t.category, t.priority)
        if st.button("Approve"):
            st.session_state.history.append(t)
            st.success("Sent")

st.sidebar.write(f"Approved: {len(st.session_state.history)}")
