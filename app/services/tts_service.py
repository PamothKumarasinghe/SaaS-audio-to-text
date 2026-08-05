from io import BytesIO

from fastapi import HTTPException
from gtts import gTTS


MAX_TEXT_LENGTH = 5000


def synthesize_speech(text: str, language: str = "en") -> bytes:
    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="Text is required")

    cleaned_text = text.strip()
    if len(cleaned_text) > MAX_TEXT_LENGTH:
        raise HTTPException(status_code=400, detail="Text is too long")

    audio_fp = BytesIO()
    try:
        gTTS(text=cleaned_text, lang=language).write_to_fp(audio_fp)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Unsupported language") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to generate speech") from exc

    return audio_fp.getvalue()