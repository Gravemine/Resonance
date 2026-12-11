
import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    username: Mapped[str | None] = mapped_column(
        String(50),
        unique=True,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    genres: Mapped[list["UserGenre"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    favourite_songs: Mapped[list["UserFavouriteSong"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
