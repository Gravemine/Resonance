
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User
from app.schemas.user import UserCreate, UserResponse

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post("/", response_model=UserResponse, status_code=201)
def create_user(
    request: UserCreate,
    db: Session = Depends(get_db),
):
    username = request.username.strip() if request.username else None

    if username == "":
        username = None

    if username is not None:
        existing_user = db.scalar(
            select(User).where(User.username == username)
        )

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Username already exists.",
            )

    user = User(username=username)

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
        return user

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not create user.",
        )
