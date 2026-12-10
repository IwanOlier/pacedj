from pacedj.models import Workout, WorkoutCreate, WorkoutKind


class WorkoutStore:
    def __init__(self) -> None:
        self._workouts: dict[int, Workout] = {}
        self._next_id = 1

    def add(self, data: WorkoutCreate) -> Workout:
        workout = Workout(id=self._next_id, **data.model_dump())
        self._workouts[workout.id] = workout
        self._next_id += 1
        return workout

    def get(self, workout_id: int) -> Workout | None:
        return self._workouts.get(workout_id)

    def list_all(self, kind: WorkoutKind | None = None) -> list[Workout]:
        workouts = self._workouts.values()
        return [w for w in workouts if kind is None or w.kind == kind]

    def delete(self, workout_id: int) -> bool:
        return self._workouts.pop(workout_id, None) is not None
