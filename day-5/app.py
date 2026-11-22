"""Class 5 - Lab C: the Support Desk app. (Slides: app-map, lab-c)

Run:   streamlit run app.py

app.py only DRAWS the screen. assistant.py does the AI work.
Flow: ticket -> triage (structured, reliable) -> policy-grounded reply (streamed)
      -> a human approves or rejects -> approvals.csv

Lab C step 2: finish the three "# TODO (Lab C)" blocks below.
Lab C step 3: add one feature from a spec (specs/history_tab.md) with a coding agent,
              then review its code with the 5 checks from the slides.
"""
import csv
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

from assistant import POLICY, stream_reply, triage
from tickets import SAMPLES

APPROVALS = Path(__file__).with_name("approvals.csv")

st.set_page_config(page_title="Support Desk", page_icon="🎧", layout="wide")
st.title("🎧 Support Desk")

for key, default in {"ticket": "", "result": None, "reply": "", "approved": 0, "ttft": None}.items():
    st.session_state.setdefault(key, default)


def load_sample():
    st.session_state.ticket = SAMPLES[st.session_state.sample]
    st.session_state.result, st.session_state.reply = None, ""


def save(decision, t, reply):
    new = not APPROVALS.exists()
    with APPROVALS.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "decision", "category", "priority", "reply"])
        w.writerow([f"{datetime.now():%Y-%m-%d %H:%M}", decision, t.category, t.priority, reply])


def timed(gen):
    """Wrap the stream to measure time to first token."""
    start = time.time()
    for i, piece in enumerate(gen):
        if i == 0:
            st.session_state.ttft = time.time() - start
        yield piece


with st.sidebar:
    st.selectbox("Sample tickets", list(SAMPLES), key="sample", on_change=load_sample, index=None,
                 placeholder="Pick a sample...")
    st.metric("Approved today", st.session_state.approved)
    with st.expander("Store policy"):
        st.text(POLICY)

ticket = st.text_area("Customer ticket", key="ticket", height=140)

if st.button("Triage", type="primary", disabled=not ticket.strip()):
    with st.spinner("Triaging..."):
        st.session_state.result = triage(ticket)
    st.session_state.reply, st.session_state.ttft = "", None

t = st.session_state.result
if t:
    # TODO (Lab C) 1: show category and priority as coloured badges instead of plain text.
    #   Hint: st.markdown(":red-background[high]") draws a red badge.
    #   high = red, medium = orange, low = green. Add a "needs human" badge too.
    st.write(f"Category: {t.category} | Priority: {t.priority} | Needs human: {t.needs_human}")
    st.write(t.summary)

    # TODO (Lab C) 2: if t.looks_like_injection is True, show st.error(...) and DON'T
    #   offer a draft reply. Test it with the "Injection attempt" sample.
    if True:
        if st.button("Draft reply"):
            # TODO (Lab C) 3: wrap the stream as timed(stream_reply(ticket, t)) so the
            #   time to first token is measured, then show it below with st.caption(...).
            st.session_state.reply = st.write_stream(stream_reply(ticket, t))
            st.rerun()

        # TODO (Lab C) 3 (continued): show st.session_state.ttft here.

        if st.session_state.reply:
            edited = st.text_area("Draft (edit before sending)", st.session_state.reply, height=220)
            c1, c2 = st.columns(2)
            if c1.button("✅ Approve & send"):
                save("approved", t, edited)
                st.session_state.approved += 1
                st.session_state.result, st.session_state.reply = None, ""
                st.toast("Sent (logged to approvals.csv)")
                st.rerun()
            if c2.button("❌ Reject"):
                save("rejected", t, edited)
                st.session_state.reply = ""
                st.toast("Rejected")
                st.rerun()
