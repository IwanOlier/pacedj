import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from pacedj.tables import SegmentRow

EASY_RUN = {
    "title": "Easy run",
    "kind": "easy",
    "segments": [
        {"duration_sec": 2700, "target_cadence_spm": 170},
    ],
}

INTERVALS = {
    "title": "Fast intervals",
    "kind": "intervals",
    "segments": [
        {"duration_sec": 600, "target_cadence_spm": 164},
        {"duration_sec": 60, "target_cadence_spm": 184},
        {"duration_sec": 120, "target_cadence_spm": 160},
    ],
}


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize("workout", [EASY_RUN, INTERVALS])
def test_create_then_get_workout(
    client: TestClient, workout: dict[str, object]
) -> None:
    created = client.post("/workouts", json=workout)
    assert created.status_code == 201

    workout_id = created.json()["id"]
    fetched = client.get(f"/workouts/{workout_id}")
    assert fetched.status_code == 200
    assert fetched.json() == {"id": workout_id, **workout}


def test_negative_duration_is_rejected(client: TestClient) -> None:
    segments = [{"duration_sec": -5, "target_cadence_spm": 170}]
    response = client.post("/workouts", json={**EASY_RUN, "segments": segments})
    assert response.status_code == 422


def test_workout_without_segments_is_rejected(client: TestClient) -> None:
    response = client.post("/workouts", json={**EASY_RUN, "segments": []})
    assert response.status_code == 422


def test_unknown_workout_returns_404(client: TestClient) -> None:
    assert client.get("/workouts/999").status_code == 404


def test_unknown_kind_is_rejected(client: TestClient) -> None:
    response = client.post("/workouts", json={**EASY_RUN, "kind": "unknown"})
    assert response.status_code == 422


def test_list_workouts(client: TestClient) -> None:
    client.post("/workouts", json=EASY_RUN)
    client.post("/workouts", json={**EASY_RUN, "title": "Long run"})

    response = client.get("/workouts")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_by_kind(client: TestClient) -> None:
    client.post("/workouts", json=EASY_RUN)
    client.post("/workouts", json={**EASY_RUN, "kind": "long"})

    response = client.get("/workouts", params={"kind": "long"})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["kind"] == "long"


def test_delete_workout(client: TestClient, session: Session) -> None:
    workout_id = client.post("/workouts", json=INTERVALS).json()["id"]

    assert client.delete(f"/workouts/{workout_id}").status_code == 204
    assert client.delete(f"/workouts/{workout_id}").status_code == 404
    assert session.scalar(select(func.count()).select_from(SegmentRow)) == 0


def test_database_rejects_segment_without_workout(session: Session) -> None:
    session.add(
        SegmentRow(
            workout_id=999999, position=1, duration_sec=60, target_cadence_spm=170
        )
    )

    with pytest.raises(IntegrityError):
        session.flush()


def test_pagination(client: TestClient) -> None:
    for number in range(3):
        client.post("/workouts", json={**EASY_RUN, "title": f"Run {number}"})

    response = client.get("/workouts", params={"limit": 2, "offset": 1})

    assert [w["title"] for w in response.json()] == ["Run 1", "Run 2"]


def test_limit_above_maximum_is_rejected(client: TestClient) -> None:
    assert client.get("/workouts", params={"limit": 101}).status_code == 422


def test_update_workout_replaces_segments(client: TestClient) -> None:
    workout_id = client.post("/workouts", json=EASY_RUN).json()["id"]
    assert client.put(f"/workouts/{workout_id}", json=INTERVALS).status_code == 200
    assert client.get(f"/workouts/{workout_id}").json() == {
        "id": workout_id,
        **INTERVALS,
    }


def test_update_unknown_workout_returns_404(client: TestClient) -> None:
    assert client.put("/workouts/999999", json=EASY_RUN).status_code == 404


def test_stats_by_kind(client: TestClient) -> None:
    client.post("/workouts", json=EASY_RUN)
    client.post("/workouts", json=INTERVALS)
    client.post("/workouts", json=INTERVALS)

    assert client.get("/workouts/stats").json() == [
        {"kind": "easy", "workouts": 1, "total_sec": 2700},
        {"kind": "intervals", "workouts": 2, "total_sec": 1560},
    ]


def test_list_does_not_run_one_query_per_workout(
    client: TestClient, session: Session, engine: Engine
) -> None:
    for _ in range(5):
        client.post("/workouts", json=INTERVALS)
    session.expunge_all()

    queries: list[str] = []

    def record(conn: object, cursor: object, statement: str, *args: object) -> None:
        if statement.startswith("SELECT"):
            queries.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    client.get("/workouts")
    event.remove(engine, "before_cursor_execute", record)

    assert len(queries) == 2
