from app.api.onboarding import router as onboarding_router
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.api.users import router as users_router
from app.core.database import engine
from app.api.mood import router as mood_router
from app.api.taste import router as taste_router
from app.api.recommendations import router as recommendations_router
from app.api.spotify import router as spotify_router

app = FastAPI(
    title="Resonance API",
    description="An AI-powered personal music discovery platform.",
    version="0.1.0",
)

app.include_router(onboarding_router)
app.include_router(users_router)
app.include_router(mood_router)
app.include_router(taste_router)
app.include_router(recommendations_router)
app.include_router(spotify_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://192.168.10.186:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MoodRequest(BaseModel):
    description: str


@app.get("/")
async def root():
    return {
        "message": "Welcome to Resonance!",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "project": "Resonance",
    }


@app.get("/health/database")
async def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        )


@app.post("/api/mood")
async def submit_mood(request: MoodRequest):
    description = request.description.strip()

    if not description:
        raise HTTPException(
            status_code=400,
            detail="Mood description cannot be empty.",
        )

    return {
        "status": "received",
        "description": description,
        "message": "Your mood description was received by Resonance!",
    }
