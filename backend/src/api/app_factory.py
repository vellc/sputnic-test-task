from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import api_router
from src.config import get_settings
from src.domain.exceptions import EmptyFileError, NotFoundError


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="File Share API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router)
    register_exception_handlers(app)
    return app


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_handler(_: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.detail})

    @app.exception_handler(EmptyFileError)
    async def empty_file_handler(_: Request, exc: EmptyFileError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": exc.detail})
