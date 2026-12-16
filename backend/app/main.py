from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings


def create_app() -> FastAPI:

    application = FastAPI(
        title=settings.APP_NAME,
        description=("Intelligent Business Analytics and Machine Learning Platform"),
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(
        api_router,
        prefix=settings.API_V1_PREFIX,
    )

    @application.get("/", tags=["Root"])
    async def root():
        return {
            "message": "Welcome to DataMind AI",
            "version": settings.APP_VERSION,
            "documentation": "/docs",
        }

    return application


app = create_app()
