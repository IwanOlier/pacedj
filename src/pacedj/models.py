from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class WorkoutKind(StrEnum):
    EASY = "easy"
    INTERVALS = "intervals"
    LONG = "long"


class WorkoutCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    kind: WorkoutKind
    duration_min: int = Field(gt=0, le=300)
    target_cadence_spm: int = Field(ge=120, le=220)  # spm = steps per minute


class Workout(WorkoutCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class KindStats(BaseModel):
    kind: WorkoutKind
    workouts: int
    total_min: int
