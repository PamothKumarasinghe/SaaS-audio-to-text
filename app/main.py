from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
import os

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_INDEX = BASE_DIR / "frontend" / "index.html"


def get_cors_origins():
	raw = os.getenv("CORS_ORIGINS", "").strip()
	if raw:
		return [origin.strip() for origin in raw.split(",") if origin.strip()]
	return []


app_env = os.getenv("APP_ENV", "development").strip().lower()
cors_origins = get_cors_origins()
if not cors_origins and app_env in {"development", "dev", "local"}:
	cors_origins = ["*"]

app.add_middleware(
	CORSMiddleware,
	allow_origins=cors_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
	expose_headers=["X-Srt-Filename"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
	return PlainTextResponse("Invalid request. Please upload a valid file.", status_code=422)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
	return PlainTextResponse(str(exc.detail), status_code=exc.status_code)


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
	return PlainTextResponse("Internal server error", status_code=500)

@app.get("/")
async def serve_index():
	if FRONTEND_INDEX.exists():
		return FileResponse(FRONTEND_INDEX, media_type="text/html")
	return PlainTextResponse("frontend/index.html not found", status_code=404)

app.include_router(router)