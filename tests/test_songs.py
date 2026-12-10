from fastapi.testclient import TestClient

SONGS = [
    {"title": "Slow Burn", "artist": "Nova", "bpm": 82},
    {"title": "City Lights", "artist": "Nova", "bpm": 120},
    {"title": "Night Sprint", "artist": "Kilo", "bpm": 184},
]


def test_duplicate_song_returns_409(client: TestClient) -> None:
    assert client.post("/songs", json=SONGS[0]).status_code == 201
    assert client.post("/songs", json=SONGS[0]).status_code == 409
    assert len(client.get("/songs").json()) == 1
