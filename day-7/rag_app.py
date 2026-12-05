"""Class 7 - A help-centre chat app with sources. (Slide: rag-app, and your take-home)

Run:   python ingest.py           (once)
       streamlit run rag_app.py

Same Streamlit ideas as Class 5: session_state keeps the chat between clicks.
Each answer shows the sections it came from, so the user can check it.
"""
import streamlit as st

from rag_core import ask

st.set_page_config(page_title="Help Centre", page_icon="💬")
st.title("💬 Help Centre")
st.caption("Answers come only from our help documents. Every answer shows its sources.")

if "chat" not in st.session_state:
    st.session_state.chat = []              # list of (role, text, hits, sources)

for role, text, hits, sources in st.session_state.chat:
    with st.chat_message(role):
        st.write(text)
        if sources:
            with st.expander(f"Sources ({len(sources)})"):
                for h in hits:
                    if h["id"] in sources:
                        st.markdown(f"**{h['source']} › {h['section']}**")
                        st.text(h["text"])

question = st.chat_input("Ask about returns, delivery, payments, warranty or your account")
if question:
    st.session_state.chat.append(("user", question, [], []))
    with st.spinner("Searching our documents..."):
        try:
            answer, hits = ask(question)
            st.session_state.chat.append(("assistant", answer.answer, hits, answer.sources))
        except SystemExit as e:                       # store not built yet
            st.session_state.chat.append(("assistant", str(e), [], []))
        except Exception:
            st.session_state.chat.append(("assistant", "Sorry, something went wrong. Please try again.", [], []))
    st.rerun()
