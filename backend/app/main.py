from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

from app.routes.content import router as content_router
from app.routes.review import router as review_router
from app.routes.scheduling import router as scheduling_router
from app.routes.publishing import router as publishing_router
from app.routes.history import router as history_router


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-assisted social media content generation, "
        "human review and durable publishing."
    ),
    version="0.5.0"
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


app.include_router(content_router)
app.include_router(review_router)
app.include_router(scheduling_router)
app.include_router(publishing_router)
app.include_router(history_router)


@app.get("/")
def root():

    return {
        "message": "Social Media Studio API",
        "version": "0.5.0"
    }


@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "service": "social-media-studio"
    }
