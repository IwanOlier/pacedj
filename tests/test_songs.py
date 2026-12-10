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


def add_songs(client: TestClient) -> None:
    for song in SONGS:
        assert client.post("/songs", json=song).status_code == 201


def test_songs_for_cadence(client: TestClient) -> None:
    add_songs(client)

    response = client.get("/songs", params={"cadence": 164})

    assert [song["title"] for song in response.json()] == ["Slow Burn"]
