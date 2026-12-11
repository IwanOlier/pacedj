from fastapi.testclient import TestClient

from pacedj.models import Segment, Song
from pacedj.playlist import best_fit, greedy_fit, plan_playlist


def test_greedy_misses_a_perfect_fit() -> None:
    durations = [400, 300, 300]

    assert sum(durations[i] for i in greedy_fit(durations, 600)) == 400
    assert sum(durations[i] for i in best_fit(durations, 600)) == 600


def test_best_fit_may_run_a_little_over() -> None:
    assert best_fit([200, 250], 420) == [0, 1]


def test_best_fit_with_no_songs() -> None:
    assert best_fit([], 600) == []


def song(song_id: int, bpm: float, duration_sec: int) -> Song:
    return Song(
        id=song_id,
        title=f"Song {song_id}",
        artist="Test",
        bpm=bpm,
        duration_sec=duration_sec,
    )


def test_a_song_is_never_played_twice() -> None:
    segments = [
        Segment(duration_sec=200, target_cadence_spm=164),
        Segment(duration_sec=200, target_cadence_spm=164),
    ]
    songs = [song(1, 82, 200), song(2, 164, 190)]

    parts = plan_playlist(segments, songs)

    assert [[s.id for s in part.songs] for part in parts] == [[1], [2]]
    assert [part.total_sec for part in parts] == [200, 190]


def test_only_matching_songs_are_used() -> None:
    segments = [Segment(duration_sec=300, target_cadence_spm=180)]
    songs = [song(1, 120, 300), song(2, 90, 280)]

    parts = plan_playlist(segments, songs)

    assert [s.id for s in parts[0].songs] == [2]


def test_playlist_for_a_workout(client: TestClient) -> None:
    for number, duration in enumerate([400, 300, 300]):
        song_data = {
            "title": f"Warm Up {number}",
            "artist": "Nova",
            "bpm": 82,
            "duration_sec": duration,
        }
        assert client.post("/songs", json=song_data).status_code == 201
    workout = {
        "title": "Easy run",
        "kind": "easy",
        "segments": [{"duration_sec": 600, "target_cadence_spm": 164}],
    }
    workout_id = client.post("/workouts", json=workout).json()["id"]

    response = client.get(f"/workouts/{workout_id}/playlist")

    assert response.status_code == 200
    part = response.json()[0]
    assert part["total_sec"] == 600
    assert [s["title"] for s in part["songs"]] == ["Warm Up 1", "Warm Up 2"]


def test_playlist_for_unknown_workout(client: TestClient) -> None:
    assert client.get("/workouts/999999/playlist").status_code == 404


def test_one_long_song_leaves_short_ones_for_later() -> None:
    segments = [
        Segment(duration_sec=600, target_cadence_spm=164),
        Segment(duration_sec=300, target_cadence_spm=164),
    ]
    songs = [song(1, 82, 300), song(2, 82, 300), song(3, 82, 600)]

    parts = plan_playlist(segments, songs)

    assert [part.total_sec for part in parts] == [600, 300]
