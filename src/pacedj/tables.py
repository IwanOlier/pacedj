from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class WorkoutRow(Base):
    __tablename__ = "workouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    kind: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    segments: Mapped[list["SegmentRow"]] = relationship(
        cascade="all, delete-orphan", order_by="SegmentRow.position"
    )


class SegmentRow(Base):
    __tablename__ = "segments"
    __table_args__ = (
        UniqueConstraint("workout_id", "position", name="uq_segments_position"),
        CheckConstraint("duration_sec > 0", name="ck_segments_duration_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    workout_id: Mapped[int] = mapped_column(
        ForeignKey("workouts.id", ondelete="CASCADE")
    )
    position: Mapped[int]
    duration_sec: Mapped[int]
    target_cadence_spm: Mapped[int]


class SongRow(Base):
    __tablename__ = "songs"
    __table_args__ = (
        UniqueConstraint("title", "artist", name="uq_songs_title_artist"),
        CheckConstraint("duration_sec > 0", name="ck_songs_duration_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    artist: Mapped[str] = mapped_column(String(200))
    bpm: Mapped[float] = mapped_column(index=True)
    duration_sec: Mapped[int]
