
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import User, UserGenre, UserFavouriteSong


def get_user_taste_profile(
    db: Session,
    user_id: UUID,
) -> dict:
    statement = (
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.genres).selectinload(UserGenre.genre),
            selectinload(User.favourite_songs).selectinload(UserFavouriteSong.song),
        )
    )

    user = db.scalar(statement)

    if user is None:
        raise ValueError("User not found.")

    genres = [
        link.genre.name
        for link in user.genres
    ]

    favourite_songs = [
        {
            "title": link.song.title,
            "artist": link.song.artist,
        }
        for link in user.favourite_songs
    ]

    return {
        "user_id": str(user.id),
        "genres": genres,
        "favourite_songs": favourite_songs,
    }
