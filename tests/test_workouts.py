from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from pacedj.main import app, get_store
from pacedj.store import WorkoutStore

EASY_RUN = {
    "title": "Easy run",
    "kind": "easy",
    "duration_min": 45,
    "target_cadence_spm": 170,
}


@pytest.fixture
def client() -> Iterator[TestClient]:
    store = WorkoutStore()
    app.dependency_overrides[get_store] = lambda: store
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_then_get_workout(client: TestClient) -> None:
    created = client.post("/workouts", json=EASY_RUN)
    assert created.status_code == 201

    workout_id = created.json()["id"]
    fetched = client.get(f"/workouts/{workout_id}")
    assert fetched.status_code == 200
    assert fetched.json() == {"id": workout_id, **EASY_RUN}


def test_negative_duration_is_rejected(client: TestClient) -> None:
    response = client.post("/workouts", json={**EASY_RUN, "duration_min": -5})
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


def test_delete_workout(client: TestClient) -> None:
    workout_id = client.post("/workouts", json=EASY_RUN).json()["id"]

    assert client.delete(f"/workouts/{workout_id}").status_code == 204
    assert client.delete(f"/workouts/{workout_id}").status_code == 404
