
from pydantic import BaseModel, Field

from app.schemas.song import FavouriteSongCreate


class OnboardingCreate(BaseModel):
    genres: list[str] = Field(
        default_factory=list,
        max_length=30,
    )

    favourite_songs: list[FavouriteSongCreate] = Field(
        default_factory=list,
        max_length=3,
    )
