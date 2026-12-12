"""Class 10 - Part C: voice in, voice out. (Slides: voice-pipeline, voice-costs)

Run:   python create_db.py && python ingest.py && python make_voice_notes.py   (once)
       python voice_note.py                          # samples/voice_note_1.mp3
       python voice_note.py my_recording.m4a         # your own voice note

  1. speech -> text       (transcription)
  2. text -> assistant    (Class 9's assistant: tools, RAG, approvals; unchanged)
  3. reply -> speech      (text-to-speech) -> samples/reply.mp3
Each step is timed, because waiting is what users notice most in voice apps.
"""
import sys
import time
from pathlib import Path

from assistant import run
from media import TRANSCRIBE_MODEL, TTS_MODEL, TTS_VOICE, client

audio = Path(sys.argv[1] if len(sys.argv) > 1 else "samples/voice_note_1.mp3")
if not audio.exists():
    raise SystemExit(f"{audio} not found. Run python make_voice_notes.py, or record your own.")

t0 = time.time()
with audio.open("rb") as f:
    transcript = client.audio.transcriptions.create(
        model=TRANSCRIBE_MODEL, file=f,
        prompt="Order IDs look like ORD-90111. Products: Nova, Zentro, AirBeat.")   # helps with names and codes
t1 = time.time()
print(f"1. TRANSCRIPT ({t1 - t0:.1f}s):\n   {transcript.text}\n")

print("2. ASSISTANT (tools):")
reply = run(transcript.text)
t2 = time.time()
print(f"\n   REPLY ({t2 - t1:.1f}s):\n   {reply}\n")

out = audio.with_name("reply.mp3")
spoken = reply.replace("Support Team", "").strip(" -\n")        # don't read the signature aloud
with client.audio.speech.with_streaming_response.create(
        model=TTS_MODEL, voice=TTS_VOICE, input=spoken,
        instructions="Warm, calm customer-support voice. Clear and not too fast.") as r:
    r.stream_to_file(out)
t3 = time.time()
print(f"3. SPOKEN REPLY saved to {out} ({t3 - t2:.1f}s)")
print(f"\nTotal: {t3 - t0:.1f}s from voice note to spoken reply")
