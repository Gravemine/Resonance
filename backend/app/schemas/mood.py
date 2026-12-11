
from pydantic import BaseModel, Field


class MoodAnalysisRequest(BaseModel):
    description: str = Field(
        min_length=3,
        max_length=2000,
        description="The user's description of their current mood or listening needs.",
    )


class MoodAnalysisResponse(BaseModel):
    summary: str

    emotional_state: list[str]

    energy_level: str
    emotional_valence: str

    desired_experience: list[str]

    musical_characteristics: list[str]

    context: str
