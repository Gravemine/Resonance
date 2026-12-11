from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Genre, Song, User, UserFavouriteSong, UserGenre
from app.schemas.onboarding import OnboardingCreate

router = APIRouter(prefix="/api/onboarding", tags=["Onboarding"])


@router.post("/{user_id}")
def save_onboarding(
    user_id: UUID,
    request: OnboardingCreate,
    db: Session = Depends(get_db),
):
    # Find the user.
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    try:
        # Remove the user's previous genre selections.
        user.genres.clear()

        # Remove the user's previous favourite songs.
        user.favourite_songs.clear()

        # Save selected genres.
        for genre_name in request.genres:
            name = genre_name.strip()

            if not name:
                continue

            genre = db.scalar(
                select(Genre).where(Genre.name == name)
            )

            if genre is None:
                genre = Genre(name=name)
                db.add(genre)
                db.flush()

            user.genres.append(
                UserGenre(genre=genre)
            )

        # Save favourite songs.
        for favourite in request.favourite_songs:
            title = favourite.title.strip()
            artist = favourite.artist.strip()

            if not title or not artist:
                raise HTTPException(
                    status_code=422,
                    detail="Song titles and artists cannot be empty.",
                )

            song = db.scalar(
                select(Song).where(
                    Song.title == title,
                    Song.artist == artist,
                )
            )

            if song is None:
                song = Song(
                    title=title,
                    artist=artist,
                )
                db.add(song)
                db.flush()

            user.favourite_songs.append(
                UserFavouriteSong(song=song)
            )

        db.commit()

        return {
            "status": "saved",
            "message": "Your musical preferences have been saved.",
            "genres_saved": len(user.genres),
            "songs_saved": len(user.favourite_songs),
        }

    except Exception:
        db.rollback()
        raise
