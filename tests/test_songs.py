from fastapi.testclient import TestClient

SONGS = [
    {"title": "Slow Burn", "artist": "Nova", "bpm": 82, "duration_sec": 200},
    {"title": "City Lights", "artist": "Nova", "bpm": 120, "duration_sec": 180},
    {"title": "Night Sprint", "artist": "Kilo", "bpm": 184, "duration_sec": 240},
]


def test_duplicate_song_returns_409(client: TestClient) -> None:
    assert client.post("/songs", json=SONGS[0]).status_code == 201
    assert client.post("/songs", json=SONGS[0]).status_code == 409
    assert len(client.get("/songs").json()) == 1


def add_songs(client: TestClient) -> None:
    for song in SONGS:
        assert client.post("/songs", json=song).status_code == 201


def test_songs_for_cadence(client: TestClient) -> None:
    add_songs(client)

    response = client.get("/songs", params={"cadence": 164})

    assert [song["title"] for song in response.json()] == ["Slow Burn"]


def test_songs_for_each_segment(client: TestClient) -> None:
    add_songs(client)
    workout = {
        "title": "Fast intervals",
        "kind": "intervals",
        "segments": [
            {"duration_sec": 600, "target_cadence_spm": 164},
            {"duration_sec": 60, "target_cadence_spm": 184},
        ],
    }
    workout_id = client.post("/workouts", json=workout).json()["id"]

    segments = client.get(f"/workouts/{workout_id}/songs").json()

    titles = [[song["title"] for song in segment["songs"]] for segment in segments]
    assert titles == [["Slow Burn"], ["Night Sprint"]]


def test_songs_for_unknown_workout_returns_404(client: TestClient) -> None:
    assert client.get("/workouts/999999/songs").status_code == 404
