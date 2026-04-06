import os
from fastapi import HTTPException
from faster_whisper import WhisperModel
from app.utils.helpers import ensure_directories, save_text_transcript
from app.services.srt_service import generate_srt

UPLOAD_FOLDER = "uploads"
TRANSCRIPT_FOLDER = "transcripts"
MAX_FILE_SIZE = 200 * 1024 * 1024  # 200 MB

model = WhisperModel("small", device = "cpu", compute_type = "int8")

ensure_directories(UPLOAD_FOLDER, TRANSCRIPT_FOLDER)

async def transcribe_file(file, language):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing file name")

    audio_path = os.path.join(UPLOAD_FOLDER, file.filename)
    contents = await file.read()

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    txt_filename = os.path.splitext(file.filename)[0] + ".txt"
    txt_path = os.path.join(TRANSCRIPT_FOLDER, txt_filename)

    try:
        with open(audio_path, "wb") as f:
            f.write(contents)

        if language == "auto":
            segments, info = model.transcribe(audio_path)
        else:
            segments, info = model.transcribe(audio_path, language = language)

        segments = list(segments)
        text = " ".join([segment.text for segment in segments])
        save_text_transcript(txt_path, text)
        srt_path = generate_srt(file.filename, segments)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to transcribe file") from exc
    finally:
        if os.path.exists(audio_path):
            os.remove(audio_path)

    srt_filename = os.path.basename(srt_path)
    return txt_path, txt_filename, srt_filename

async def transcribe_youtube(url, language):
    from app.services.youtube_service import download_youtube_video

    audio_path = None
    srt_path = None
    txt_path = os.path.join(TRANSCRIPT_FOLDER, "youtube.txt")

    try:
        audio_path = download_youtube_video(url)
        if language == "auto":
            segments, info = model.transcribe(audio_path)
        else:
            segments, info = model.transcribe(audio_path, language = language)

        segments = list(segments)
        text = " ".join([segment.text for segment in segments])
        save_text_transcript(txt_path, text)
        srt_path = generate_srt("youtube.srt", segments)
        srt_filename = os.path.basename(srt_path)
        return txt_path, "youtube.txt", srt_filename

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to transcribe YouTube video") from exc
    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

