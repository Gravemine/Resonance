
from pydantic import BaseModel, ConfigDict, Field


class FavouriteSongCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    artist: str = Field(min_length=1, max_length=255)


class FavouriteSongResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    artist: str
