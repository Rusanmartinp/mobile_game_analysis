"""SQLAlchemy ORM models."""

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for ORM models."""


class Player(Base):
    """One player in the Cookie Cats experiment."""

    __tablename__ = "players"
    __table_args__ = (
        CheckConstraint("version IN ('gate_30', 'gate_40')", name="ck_players_version"),
        CheckConstraint("sum_gamerounds >= 0", name="ck_players_game_rounds"),
    )

    userid: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    version: Mapped[str] = mapped_column(String(20), nullable=False)
    sum_gamerounds: Mapped[int] = mapped_column(Integer, nullable=False)
    retention_1: Mapped[bool] = mapped_column(Boolean, nullable=False)
    retention_7: Mapped[bool] = mapped_column(Boolean, nullable=False)
    loaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
