from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class WorkoutKind(StrEnum):
    EASY = "easy"
    INTERVALS = "intervals"
    LONG = "long"


class Segment(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    duration_sec: int = Field(gt=0, le=18_000)
    target_cadence_spm: int = Field(ge=120, le=220)  # spm = steps per minute


class WorkoutCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    kind: WorkoutKind
    segments: list[Segment] = Field(min_length=1, max_length=50)


class Workout(WorkoutCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class KindStats(BaseModel):
    kind: WorkoutKind
    workouts: int
    total_sec: int


class SongCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    artist: str = Field(min_length=1, max_length=200)
    bpm: float = Field(gt=0, le=300)
    duration_sec: int = Field(gt=0, le=3_600)


class Song(SongCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class SegmentSongs(BaseModel):
    segment: Segment
    songs: list[Song]


class TempoEstimate(BaseModel):
    bpm: float


class AudioSummary(TempoEstimate):
    duration_sec: int


class PlaylistPart(BaseModel):
    segment: Segment
    songs: list[Song]
    total_sec: int
