
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.mood import MoodAnalysisResponse


class RecommendationRequest(BaseModel):
    user_id: UUID
    description: str = Field(min_length=3, max_length=2000)


class MusicalDirection(BaseModel):
    summary: str
    preferred_characteristics: list[str]
    characteristics_to_avoid: list[str]
    discovery_direction: list[str]
    search_tags: list[str]
    spotify_search_queries: list[str]
    reasoning: str


class RecommendationResponse(BaseModel):
    mood_analysis: MoodAnalysisResponse
    musical_direction: MusicalDirection
