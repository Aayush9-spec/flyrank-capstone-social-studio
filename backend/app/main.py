
from fastapi import FastAPI

app = FastAPI(
    title="Social Media Studio",
    description=(
        "A reliable social media campaign "
        "generation and publishing system."
    ),
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Social Media Studio",
        "version": "0.1.0"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "social-media-studio"
    }
