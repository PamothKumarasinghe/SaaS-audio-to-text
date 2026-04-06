import os
import uuid
import yt_dlp
from fastapi import HTTPException
from yt_dlp.utils import DownloadError

UPLOAD_FOLDER = "uploads"

def download_youtube_video(url):
    base_name = f"youtube_{uuid.uuid4().hex}"
    output_template = os.path.join(UPLOAD_FOLDER, base_name + ".%(ext)s")
    output_path = os.path.join(UPLOAD_FOLDER, base_name + ".mp3")

    ydl_opts = {
        'format' : 'bestaudio/best',
        'outtmpl' : output_template,
        'postprocessors' : [{
            'key' : 'FFmpegExtractAudio',
            'preferredcodec' : 'mp3',
            'preferredquality' : '192',
        }],
        'quiet' : True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except DownloadError as exc:
        message = str(exc)
        lowered = message.lower()
        if "video is not available" in lowered or "private video" in lowered or "sign in to confirm" in lowered:
            raise HTTPException(status_code=400, detail="YouTube video is unavailable or restricted") from exc
        raise HTTPException(status_code=502, detail="Failed to download audio from YouTube") from exc

    if not os.path.exists(output_path):
        raise HTTPException(status_code=500, detail="YouTube audio extraction failed")

    return output_path