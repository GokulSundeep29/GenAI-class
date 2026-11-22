"""Class 5 - Streamlit basics. (Slide: st-code)  Live-code this together.

Run:   streamlit run step1_hello.py

Input, button, output: about 10 lines. Every click re-runs the whole script
from the top, which is simple, but it means normal variables are forgotten...
(see step2_state.py)
"""
import streamlit as st

from assistant import triage

st.title("Support Desk")
ticket = st.text_area("Customer ticket")

if st.button("Triage") and ticket:
    with st.spinner("Thinking..."):
        t = triage(ticket)
    st.metric("Category", t.category)
    st.metric("Priority", t.priority)
    st.write(t.summary)
