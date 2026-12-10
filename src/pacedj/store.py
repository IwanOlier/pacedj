from sqlalchemy import func, select
from sqlalchemy.orm import Session

from pacedj.models import KindStats, Workout, WorkoutCreate, WorkoutKind
from pacedj.tables import WorkoutRow


class WorkoutStore:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, data: WorkoutCreate) -> Workout:
        row = WorkoutRow(**data.model_dump(mode="json"))
        self._session.add(row)
        self._session.commit()
        return Workout.model_validate(row)

    def get(self, workout_id: int) -> Workout | None:
        row = self._session.get(WorkoutRow, workout_id)
        return Workout.model_validate(row) if row else None

    def list_all(
        self, kind: WorkoutKind | None = None, limit: int = 20, offset: int = 0
    ) -> list[Workout]:
        query = select(WorkoutRow).order_by(WorkoutRow.id).limit(limit).offset(offset)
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
        for field, value in data.model_dump(mode="json").items():
            setattr(row, field, value)
        self._session.commit()
        return Workout.model_validate(row)

    def stats(self) -> list[KindStats]:
        query = (
            select(
                WorkoutRow.kind,
                func.count().label("workouts"),
                func.sum(WorkoutRow.duration_min).label("total_min"),
            )
            .group_by(WorkoutRow.kind)
            .order_by(WorkoutRow.kind)
        )
        rows = self._session.execute(query).mappings()
        return [KindStats.model_validate(dict(row)) for row in rows]
