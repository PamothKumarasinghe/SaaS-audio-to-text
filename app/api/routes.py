import os
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from app.services.whisper_service import transcribe_file, transcribe_youtube

router = APIRouter()
TRANSCRIPT_FOLDER = "transcripts"

@router.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str = Form("auto")
):
    output_path, output_name, srt_filename = await transcribe_file(file, language)

    response = FileResponse(
        path=output_path,
        filename=output_name,
        media_type="text/plain"
    )
    response.headers["X-Srt-Filename"] = srt_filename
    return response

@router.post("/transcribe-youtube")
async def transcribe_youtube_endpoint(
    url: str = Form(...),
    language: str = Form("auto")
):
    output_path, output_name, srt_filename = await transcribe_youtube(url, language)
    response = FileResponse(
        path = output_path,
        filename = output_name,
        media_type = "text/plain"
    )
    response.headers["X-Srt-Filename"] = srt_filename
    return response

@router.get("/transcribe/srt/{srt_filename}")
async def download_srt(srt_filename: str):
    if os.path.basename(srt_filename) != srt_filename or not srt_filename.endswith(".srt"):
        raise HTTPException(status_code=400, detail="Invalid SRT file name")

    srt_path = os.path.join(TRANSCRIPT_FOLDER, srt_filename)
    if not os.path.exists(srt_path):
        raise HTTPException(status_code=404, detail="SRT file not found")

    return FileResponse(
        path=srt_path,
        filename=srt_filename,
        media_type="application/x-subrip"
    )