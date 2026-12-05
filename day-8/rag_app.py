"""Class 8 - The help-centre chat with a search-mode switch and a retrieval panel.

Run:   python ingest.py           (once)
       streamlit run rag_app.py

Change the mode in the sidebar and ask the same question: you can SEE which
sections each mode retrieves, which is how you debug a RAG app.
"""
import streamlit as st

from rag_core import MODES, ask

st.set_page_config(page_title="Help Centre", page_icon="💬", layout="wide")
st.title("💬 Help Centre")

with st.sidebar:
    mode = st.radio("Search mode", MODES, index=MODES.index("hybrid+rerank"))
    st.caption("vector = meaning · keyword = exact words (BM25) · hybrid = both · "
               "+rerank = a model re-orders the top 10")
    if st.button("Clear chat"):
        st.session_state.chat = []

if "chat" not in st.session_state:
    st.session_state.chat = []      # (role, text, mode, hits, sources)

for role, text, used_mode, hits, sources in st.session_state.chat:
    with st.chat_message(role):
        st.write(text)
        if hits:
            with st.expander(f"Retrieved with {used_mode}: {len(hits)} sections, {len(sources)} cited"):
                for h in hits:
                    mark = "✅ cited" if h["id"] in sources else "not cited"
                    st.markdown(f"**{h['source']} › {h['section']}** · {mark}")

question = st.chat_input("Ask about returns, delivery, payments, warranty, products or error codes")
if question:
    st.session_state.chat.append(("user", question, None, [], []))
    with st.spinner(f"Searching ({mode})..."):
        try:
            answer, hits = ask(question, mode=mode)
            st.session_state.chat.append(("assistant", answer.answer, mode, hits, answer.sources))
        except SystemExit as e:
            st.session_state.chat.append(("assistant", str(e), None, [], []))
        except Exception:
            st.session_state.chat.append(("assistant", "Sorry, something went wrong. Please try again.", None, [], []))
    st.rerun()
