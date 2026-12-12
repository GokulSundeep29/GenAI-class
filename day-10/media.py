"""Class 10: small helpers to send pictures, PDFs and audio to the model.

An image or PDF goes INSIDE the user message, next to the text, as base64:
    {"role": "user", "content": [ {"type": "input_text", ...}, {"type": "input_image", ...} ]}
"""
import base64
import mimetypes
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(timeout=120, max_retries=2)

MODEL = "gpt-5.4-mini"                 # reads images and PDFs too
TRANSCRIBE_MODEL = "gpt-transcribe"    # speech -> text ("whisper-1" also works)
TTS_MODEL = "gpt-4o-mini-tts"          # text -> speech
TTS_VOICE = "coral"


def _b64(path: Path) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode()


def image_part(path, detail: str = "auto") -> dict:
    """A photo or screenshot (png, jpg, webp)."""
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    return {"type": "input_image", "image_url": f"data:{mime};base64,{_b64(path)}", "detail": detail}


def image_bytes_part(data: bytes, mime: str = "image/png") -> dict:
    """Same, from bytes (e.g. a Streamlit upload)."""
    return {"type": "input_image", "image_url": f"data:{mime};base64,{base64.b64encode(data).decode()}"}


def pdf_part(path) -> dict:
    """A PDF: the API reads both its text and its page images."""
    return {"type": "input_file", "filename": Path(path).name,
            "file_data": f"data:application/pdf;base64,{_b64(path)}"}


def file_part(path) -> dict:
    """Pick the right part for a picture or a PDF."""
    return pdf_part(path) if str(path).lower().endswith(".pdf") else image_part(path)


def user_message(text: str, *parts: dict) -> list[dict]:
    return [{"role": "user", "content": [{"type": "input_text", "text": text}, *parts]}]
