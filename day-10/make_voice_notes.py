"""Class 10 - Part C: make sample voice notes with text-to-speech. (Slide: tts)

Run:   python make_voice_notes.py

Creates samples/voice_note_1.mp3 ... so everyone has the same audio to test with.
Better still: record your own on your phone and use that file.
`instructions` controls HOW it sounds (tone, speed, emotion) - try changing them.
"""
from pathlib import Path

from media import TTS_MODEL, TTS_VOICE, client

NOTES = [
    ("voice_note_1.mp3",
     "Hi, this is Rahul. I ordered earbuds, order number O R D nine zero one one one, nine days ago "
     "and they still haven't arrived. Can you tell me where they are?",
     "Speak like a mildly annoyed customer leaving a voice message, Indian English accent, natural pace."),
    ("voice_note_2.mp3",
     "Hello, my laptop from order O R D seven seven one two zero came with a cracked screen. "
     "I got it two days ago. I want a full refund please.",
     "Speak like an upset but polite customer, Indian English accent, slightly fast."),
]


def main():
    out = Path(__file__).with_name("samples")
    out.mkdir(exist_ok=True)
    for name, text, how in NOTES:
        with client.audio.speech.with_streaming_response.create(
                model=TTS_MODEL, voice=TTS_VOICE, input=text, instructions=how) as r:
            r.stream_to_file(out / name)
        print(f"Saved samples/{name}")


if __name__ == "__main__":
    main()
