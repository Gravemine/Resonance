
import httpx

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.recommendation import RecommendationRequest
from app.services.taste_profile import get_user_taste_profile
from app.services.combined_analysis import analyse_and_create_direction
from app.services.recommendation_pipeline import generate_track_recommendations

router = APIRouter(
    prefix="/api/recommendations",
    tags=["Recommendations"],
)


@router.post("/direction")
async def generate_musical_direction(
    request: RecommendationRequest,
    db: Session = Depends(get_db),
):
    try:
        taste = get_user_taste_profile(
            db,
            request.user_id,
        )

        result = await analyse_and_create_direction(
            request.description,
            taste,
        )

        return result

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the AI service.",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The AI service took too long to respond.",
        )

    except httpx.HTTPStatusError as exc:
        print(
            f"AI service error: "
            f"{exc.response.status_code} - "
            f"{exc.response.text[:500]}"
        )
        raise HTTPException(
            status_code=502,
            detail="The AI service returned an error.",
        )


@router.post("/tracks")
async def get_recommended_tracks(
    request: RecommendationRequest,
    db: Session = Depends(get_db),
):
    try:
        taste = get_user_taste_profile(
            db,
            request.user_id,
        )

        result = await analyse_and_create_direction(
            request.description,
            taste,
        )

        tracks = await generate_track_recommendations(
            musical_direction=result.musical_direction,
            taste=taste,
        )

        return {
            "mood_analysis": result.mood_analysis,
            "musical_direction": result.musical_direction,
            "tracks": tracks,
        }

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to an external service.",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="A service took too long to respond.",
        )

    except httpx.HTTPStatusError as exc:
        print(
            f"External service error: "
            f"{exc.response.status_code} - "
            f"{exc.response.text[:500]}"
        )
        raise HTTPException(
            status_code=502,
            detail="An external service returned an error.",
        )
