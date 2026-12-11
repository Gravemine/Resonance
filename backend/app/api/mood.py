
import httpx

from fastapi import APIRouter, HTTPException

from app.schemas.mood import (
    MoodAnalysisRequest,
    MoodAnalysisResponse,
)
from app.services.mood_analysis import analyse_mood


router = APIRouter(
    prefix="/api/mood",
    tags=["Mood Analysis"],
)


@router.post(
    "/analyse",
    response_model=MoodAnalysisResponse,
)
async def analyse_user_mood(
    request: MoodAnalysisRequest,
):
    try:
        return await analyse_mood(request)

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the local AI service.",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The AI service took too long to respond.",
        )

    except (ValueError, KeyError):
        raise HTTPException(
            status_code=502,
            detail="The AI service returned an invalid response.",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="The AI service returned an error.",
        )
