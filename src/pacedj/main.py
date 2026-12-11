from typing import Annotated

from fastapi import Depends, FastAPI, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from pacedj.audio import AudioError, load_excerpt, recording_seconds
from pacedj.database import get_session
from pacedj.models import (
    AudioSummary,
    KindStats,
    PlaylistPart,
    SegmentSongs,
    Song,
    SongCreate,
    TempoEstimate,
    Workout,
    WorkoutCreate,
    WorkoutKind,
)
from pacedj.neural import estimate_bpm
from pacedj.playlist import plan_playlist
from pacedj.song_store import DuplicateSongError, SongStore
from pacedj.store import WorkoutStore

MAX_UPLOAD_BYTES = 30 * 1024 * 1024

app = FastAPI(title="PaceDJ API", version="0.2.0")


def get_store(session: Annotated[Session, Depends(get_session)]) -> WorkoutStore:
    return WorkoutStore(session)


StoreDep = Annotated[WorkoutStore, Depends(get_store)]


def get_song_store(session: Annotated[Session, Depends(get_session)]) -> SongStore:
    return SongStore(session)


SongStoreDep = Annotated[SongStore, Depends(get_song_store)]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/workouts", status_code=status.HTTP_201_CREATED)
def create_workout(data: WorkoutCreate, store: StoreDep) -> Workout:
    return store.add(data)


@app.get("/workouts")
def list_workouts(
    store: StoreDep,
    kind: WorkoutKind | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Workout]:
    return store.list_all(kind=kind, limit=limit, offset=offset)


@app.get("/workouts/stats")
def workout_stats(store: StoreDep) -> list[KindStats]:
    return store.stats()


@app.get("/workouts/{workout_id}")
def get_workout(workout_id: int, store: StoreDep) -> Workout:
    workout = store.get(workout_id)
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    return workout


@app.delete("/workouts/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workout(workout_id: int, store: StoreDep) -> None:
    if not store.delete(workout_id):
        raise HTTPException(status_code=404, detail="Workout not found")


@app.put("/workouts/{workout_id}")
def update_workout(workout_id: int, data: WorkoutCreate, store: StoreDep) -> Workout:
    workout = store.update(workout_id, data)
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    return workout


@app.post("/songs", status_code=status.HTTP_201_CREATED)
def create_song(data: SongCreate, store: SongStoreDep) -> Song:
    try:
        return store.add(data)
    except DuplicateSongError as error:
        raise HTTPException(status_code=409, detail="Song already exists") from error


@app.get("/songs")
def list_songs(
    store: SongStoreDep,
    cadence: Annotated[int | None, Query(ge=120, le=220)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Song]:
    return store.list_all(cadence=cadence, limit=limit)


@app.get("/workouts/{workout_id}/songs")
def songs_for_workout(
    workout_id: int, workouts: StoreDep, songs: SongStoreDep
) -> list[SegmentSongs]:
    workout = workouts.get(workout_id)
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    cadences = {segment.target_cadence_spm for segment in workout.segments}
    matches = {cadence: songs.list_all(cadence=cadence) for cadence in cadences}
    return [
        SegmentSongs(segment=segment, songs=matches[segment.target_cadence_spm])
        for segment in workout.segments
    ]


def analyze_audio(file: UploadFile) -> AudioSummary:
    if file.size is None or file.size > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large")
    try:
        duration = recording_seconds(file.file)
        samples, sample_rate = load_excerpt(file.file)
        bpm = estimate_bpm(samples, sample_rate)
    except AudioError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return AudioSummary(bpm=bpm, duration_sec=duration)


AudioDep = Annotated[AudioSummary, Depends(analyze_audio)]


@app.post("/tempo")
def detect_tempo(audio: AudioDep) -> TempoEstimate:
    return TempoEstimate(bpm=audio.bpm)


@app.post("/songs/from-audio", status_code=status.HTTP_201_CREATED)
def create_song_from_audio(
    title: Annotated[str, Form(min_length=1, max_length=200)],
    artist: Annotated[str, Form(min_length=1, max_length=200)],
    audio: AudioDep,
    store: SongStoreDep,
) -> Song:
    data = SongCreate(
        title=title, artist=artist, bpm=audio.bpm, duration_sec=audio.duration_sec
    )
    return create_song(data, store)


@app.get("/workouts/{workout_id}/playlist")
def playlist_for_workout(
    workout_id: int, workouts: StoreDep, songs: SongStoreDep
) -> list[PlaylistPart]:
    workout = workouts.get(workout_id)
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    candidates: dict[int, Song] = {}
    for cadence in {segment.target_cadence_spm for segment in workout.segments}:
        for song in songs.list_all(cadence=cadence, limit=100):
            candidates[song.id] = song
    return plan_playlist(workout.segments, list(candidates.values()))
