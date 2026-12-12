# Class 10: Multimodal and voice

Customers don't only type. They send a photo of the damaged item, a PDF invoice, or a voice note.
The assistant turns each into text or structured fields, then uses Class 9's tools as before.

## Setup
```
pip install -r requirements.txt
python create_db.py          # run on the DAY of class: the 48-hour damage rule uses today's date
python ingest.py
python make_voice_notes.py   # creates samples/voice_note_1.mp3 and _2.mp3 with text-to-speech
```

## What to run, and when

| Slide | Run | What it shows |
|---|---|---|
| vision-code | `python vision_basics.py` | a photo + a question |
| damage-schema, damage-decision | `python damage_check.py` | photo -> DamageReport -> decision in code (3 photos: cracked, fine, blurry) |
| **Lab A** | `python vision_basics.py your_photo.jpg "..."` | photos from your own phone |
| invoice-check | `python read_invoice.py` | invoice photo and PDF -> fields -> compared with orders.db |
| tts | `python make_voice_notes.py` | text -> speech, with tone instructions |
| voice-pipeline | `python voice_note.py` | voice note -> transcript -> assistant (tools) -> spoken reply, timed |
| assistant-v8 | `streamlit run app.py` | ticket + photo + voice note in one screen |

## Files
- `media.py`: model names and helpers to attach images, PDFs and audio
- `samples/`: a cracked laptop, a phone with no damage, a blurry photo, an invoice image and an invoice PDF.
  Replace them with real photos for a better demo.
- `damage_check.py`, `read_invoice.py`, `voice_note.py`, `app.py`: see the table
- From Class 9, unchanged: `tools.py`, `assistant.py`, `create_db.py`, `rag_core.py`, `ingest.py`, `docs/`

Models: `gpt-5.4-mini` (text, images, PDFs), `gpt-transcribe` (speech to text; `whisper-1` also works),
`gpt-4o-mini-tts` (text to speech). Change them in `media.py`.
