from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from pacedj.models import KindStats, Segment, Workout, WorkoutCreate, WorkoutKind
from pacedj.tables import SegmentRow, WorkoutRow


def _segment_rows(segments: list[Segment]) -> list[SegmentRow]:
    return [
        SegmentRow(position=position, **segment.model_dump())
        for position, segment in enumerate(segments, start=1)
    ]


class WorkoutStore:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, data: WorkoutCreate) -> Workout:
        row = WorkoutRow(
            title=data.title,
            kind=data.kind.value,
            segments=_segment_rows(data.segments),
        )
        self._session.add(row)
        self._session.commit()
        return Workout.model_validate(row)

    def get(self, workout_id: int) -> Workout | None:
        row = self._session.get(WorkoutRow, workout_id)
        return Workout.model_validate(row) if row else None

    def list_all(
        self, kind: WorkoutKind | None = None, limit: int = 20, offset: int = 0
    ) -> list[Workout]:
        query = (
            select(WorkoutRow)
            .options(selectinload(WorkoutRow.segments))
            .order_by(WorkoutRow.id)
            .limit(limit)
            .offset(offset)
        )
        if kind is not None:
            query = query.where(WorkoutRow.kind == kind)
        return [Workout.model_validate(row) for row in self._session.scalars(query)]

    def delete(self, workout_id: int) -> bool:
        row = self._session.get(WorkoutRow, workout_id)
        if row is None:
            return False
        self._session.delete(row)
        self._session.commit()
        return True

    def update(self, workout_id: int, data: WorkoutCreate) -> Workout | None:
        row = self._session.get(WorkoutRow, workout_id)
        if row is None:
            return None
        row.title = data.title
        row.kind = data.kind.value
        row.segments.clear()
        self._session.flush()
        row.segments = _segment_rows(data.segments)
        self._session.commit()
        return Workout.model_validate(row)

    def stats(self) -> list[KindStats]:
        query = (
            select(
                WorkoutRow.kind,
                func.count(WorkoutRow.id.distinct()).label("workouts"),
                func.sum(SegmentRow.duration_sec).label("total_sec"),
            )
            .join(SegmentRow, SegmentRow.workout_id == WorkoutRow.id)
            .group_by(WorkoutRow.kind)
            .order_by(WorkoutRow.kind)
        )
        rows = self._session.execute(query).mappings()
        return [KindStats.model_validate(dict(row)) for row in rows]
