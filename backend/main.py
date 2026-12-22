from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes.clickbait import router as clickbait_router
from backend.api.routes.fake_news import router as fake_news_router
from backend.api.routes.headline_drift import (
    router as headline_drift_router
)
app = FastAPI(
    title="Fake News & Clickbait Classifier API",
    description="AI-powered Fake News, Clickbait and Headline Drift Detection",
    version="1.0.0"
)

# CORS configuration for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register feature routes
app.include_router(clickbait_router)
app.include_router(fake_news_router)
app.include_router(headline_drift_router)
@app.get("/")
def root():
    return {
        "message": "Fake News & Clickbait Classifier API is running",
        "status": "success"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }