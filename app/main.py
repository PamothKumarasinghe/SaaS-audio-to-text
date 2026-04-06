from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.routes import router
import os

app = FastAPI()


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

# Serve static files
if os.path.exists("static"):
	app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve index.html at root
@app.get("/")
async def serve_index():
	if os.path.exists("index.html"):
		return FileResponse("index.html", media_type="text/html")
	return PlainTextResponse("index.html not found", status_code=404)

app.include_router(router)