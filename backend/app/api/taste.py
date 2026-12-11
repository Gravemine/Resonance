
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.taste_profile import get_user_taste_profile

router = APIRouter(
    prefix="/api/taste",
    tags=["Musical Taste"],
)


@router.get("/{user_id}")
def get_taste_profile(
    user_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        return get_user_taste_profile(db, user_id)

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )
