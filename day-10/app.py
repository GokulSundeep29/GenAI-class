"""Class 10 - Support Desk v8: a ticket with an optional photo or voice note. (Slide: assistant-v8)

Run:   python create_db.py && python ingest.py     (once)
       streamlit run app.py

  - Voice note?  -> transcribed, and the transcript becomes the ticket text
  - Photo?       -> checked for damage (damage_check.py), result added to the ticket
  - Then Class 9's assistant answers with its tools, and the reply can be played aloud
"""
import tempfile
from pathlib import Path

import streamlit as st

from assistant import run
from damage_check import decide, inspect
from media import TRANSCRIBE_MODEL, TTS_MODEL, TTS_VOICE, client

st.set_page_config(page_title="Support Desk v8", page_icon="🎧", layout="wide")
st.title("🎧 Support Desk v8")
st.caption("Text, a photo, or a voice note. The AI drafts; a human agent approves.")

left, right = st.columns(2)
with left:
    ticket = st.text_area("Ticket", placeholder="e.g. My laptop from ORD-77120 arrived with a cracked screen")
    order_id = st.text_input("Order ID (for photo checks)", value="ORD-77120")
    photo = st.file_uploader("Photo (optional)", type=["png", "jpg", "jpeg", "webp"])
    voice = st.audio_input("Or record a voice note") if hasattr(st, "audio_input") else None
    voice_file = st.file_uploader("...or upload one", type=["mp3", "m4a", "wav", "webm"])
    go = st.button("Draft reply", type="primary")

if go:
    with right:
        text = ticket
        audio = voice or voice_file
        if audio is not None:
            with st.spinner("Transcribing..."):
                tr = client.audio.transcriptions.create(model=TRANSCRIBE_MODEL,
                                                        file=(getattr(audio, "name", "note.wav"), audio.getvalue()))
            st.markdown("**Transcript**")
            st.info(tr.text)
            text = (text + "\n" + tr.text).strip()
        if photo is not None:
            st.image(photo, width=320)
            with tempfile.NamedTemporaryFile(suffix=Path(photo.name).suffix, delete=False) as tmp:
                tmp.write(photo.getvalue())
            with st.spinner("Checking the photo..."):
                report = inspect(tmp.name)
            decision = decide(report, order_id)
            st.markdown("**Photo check**")
            st.json(report.model_dump() if report else {})
            st.warning(decision)
            text += f"\n[Photo check by our system: {report.description if report else 'none'}. {decision}]"
        if not text.strip():
            st.error("Type a ticket, add a photo, or record a voice note.")
            st.stop()
        with st.spinner("Assistant is working (tools)..."):
            reply = run(text, verbose=False)
        st.markdown("**Draft reply**")
        st.success(reply)
        with st.spinner("Making audio..."):
            speech = client.audio.speech.create(model=TTS_MODEL, voice=TTS_VOICE,
                                                input=reply.replace("Support Team", ""))
        st.audio(speech.content, format="audio/mp3")
