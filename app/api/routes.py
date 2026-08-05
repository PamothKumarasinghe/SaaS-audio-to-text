from fastapi import APIRouter, UploadFile, File, Form, Body
from fastapi.responses import StreamingResponse
from io import BytesIO
from app.services.whisper_service import transcribe_file, transcribe_youtube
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

# @router.post("/transcribe-youtube")
# async def transcribe_youtube_endpoint(
#     url: str = Form(...),
#     language: str = Form("auto")
# ):
#     output_path, output_name, srt_filename = await transcribe_youtube(url, language)
#     response = FileResponse(
#         path = output_path,
#         filename = output_name,
#         media_type = "text/plain"
#     )
#     response.headers["X-Srt-Filename"] = srt_filename
#     return response

