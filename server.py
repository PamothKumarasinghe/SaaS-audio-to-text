import os
from app.main import app


def _get_env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_env_int(name, default):
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = _get_env_int("APP_PORT", 8000)
    reload = _get_env_bool("APP_RELOAD", False)
    uvicorn.run("app.main:app", host=host, port=port, reload=reload)
