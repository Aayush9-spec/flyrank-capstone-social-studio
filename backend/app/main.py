from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes.content import router


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A reliable social media campaign "
        "generation and publishing system."
    ),
    version="0.2.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(router)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Welcome to Social Media Studio",
        "version": "0.2.0"
    }


@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "social-media-studio"
    }
    