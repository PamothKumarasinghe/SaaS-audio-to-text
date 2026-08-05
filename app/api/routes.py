from fastapi import APIRouter, UploadFile, File, Form, Body
from fastapi.responses import StreamingResponse
from io import BytesIO
from app.services.whisper_service import transcribe_file
from app.services.tts_service import synthesize_speech

router = APIRouter()

@router.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str = Form("auto")
):
    return await transcribe_file(file, language)


@router.post("/tts")
async def text_to_speech(
    text: str = Body(..., embed=True),
    language: str = Body("en", embed=True)
):
    mp3_bytes = synthesize_speech(text, language)
    headers = {
        "Content-Disposition": 'attachment; filename="speech.mp3"'
    }
    return StreamingResponse(BytesIO(mp3_bytes), media_type="audio/mpeg", headers=headers)

