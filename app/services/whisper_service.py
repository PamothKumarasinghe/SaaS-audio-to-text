import os
import tempfile
import asyncio
from fastapi import HTTPException
from faster_whisper import WhisperModel
from app.services.srt_service import generate_srt_text

MAX_FILE_SIZE = 200 * 1024 * 1024  # 200 MB

model = WhisperModel("small", device = "cpu", compute_type = "int8")

async def transcribe_file(file, language):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing file name")

    file_size = 0
    audio_path = None
    try:
        suffix = os.path.splitext(file.filename)[1] or ".bin"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            audio_path = temp_file.name

            while chunk := await file.read(1024 * 1024):
                file_size += len(chunk)
                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(status_code=400, detail="File too large")
                temp_file.write(chunk)

        if file_size == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        if language == "auto":
            segments, info = await asyncio.to_thread(model.transcribe, audio_path)
        else:
            segments, info = await asyncio.to_thread(model.transcribe, audio_path, language=language)

        segments = list(segments)
        text = " ".join([segment.text for segment in segments])
        srt_text = generate_srt_text(segments)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to transcribe file") from exc
    finally:
        if os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except Exception:
                pass

    base_name = os.path.splitext(os.path.basename(file.filename))[0]
    return {
        "txt_filename": f"{base_name}.txt",
        "srt_filename": f"{base_name}.srt",
        "text": text,
        "srt_text": srt_text,
    }

async def transcribe_youtube(url, language):
    from app.services.youtube_service import download_youtube_video

    audio_path = None

    try:
        audio_path = download_youtube_video(url)
        if language == "auto":
            segments, info = model.transcribe(audio_path)
        else:
            segments, info = model.transcribe(audio_path, language = language)

        segments = list(segments)
        text = " ".join([segment.text for segment in segments])
        srt_text = generate_srt_text(segments)
        return {
            "txt_filename": "youtube.txt",
            "srt_filename": "youtube.srt",
            "text": text,
            "srt_text": srt_text,
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to transcribe YouTube video") from exc
    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

