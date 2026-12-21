"""ASGI entry point: uvicorn {{project_slug}}.main:app"""

import logging
import time

from fastapi import FastAPI, Request

from .api.routes import router
from .logging_config import configure_logging
from .settings import get_settings

log = logging.getLogger("{{project_slug}}.access")


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title="{{project_name}}", version="0.1.0")

    @app.middleware("http")
    async def access_log(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        log.info(
            "request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": round((time.perf_counter() - start) * 1000, 1),
            },
        )
        return response

    app.include_router(router)
    return app


app = create_app()
