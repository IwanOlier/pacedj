# PaceDJ

PaceDJ is an AI running coach that plans a workout and builds a playlist matching the runner's cadence.

**Status:** early development. The API stores workouts and songs in PostgreSQL , finds the tempo of an audio file and suggests songs for each part of a workout.


## Example

A workout is made of segments, each with a target cadence in steps per minute. `GET /workouts/3/songs` returns matching songs for each one:

```json
[
  {
    "segment": {"duration_sec": 600, "target_cadence_spm": 164},
    "songs": [{"title": "Slow Burn", "artist": "Nova", "bpm": 82, "id": 1}]
  },
  {
    "segment": {"duration_sec": 60, "target_cadence_spm": 184},
    "songs": [{"title": "Night Sprint", "artist": "Kilo", "bpm": 184, "id": 2}]
  }
]
```

Slow Burn fits a cadence of 164 because the runner takes two steps per beat.


## Tempo detection

`POST /songs/from-audio` finds the tempo of a recording and saves the song. The detector is built with NumPy: a short-time Fourier transform, the increase in energy between frames, then an autocorrelation to find the repeating beat.

Compared with [librosa](https://librosa.org/) on 29 generated metronomes with background noise, from 60 to 200 BPM:

| Detector | Exact tempo (within 4%) | Half or double accepted |
| --- | --- | --- |
| PaceDJ | 19/29 | 29/29 |
| librosa | 24/29 | 29/29 |

PaceDJ often reports half of a fast tempo. This is fine for running, because a runner can take two steps per beat. Generated metronomes are easier than real music, so these scores do not predict the accuracy on every song.

Run the comparison with `uv run --group bench python scripts/benchmark_tempo.py`. It also compares both detectors on the `.ogg` files in `audio/`.


## Run with Docker

Requires [Docker](https://www.docker.com/).

```bash
docker compose build
docker compose run --rm api alembic upgrade head
docker compose up -d --wait
```

Open http://127.0.0.1:8000/docs to try the API.

## Develop locally

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```bash
cp .env.example .env
docker compose stop api
docker compose up -d --wait db
docker compose exec db createdb -U pacedj pacedj_test
uv sync
uv run alembic upgrade head
uv run fastapi dev src/pacedj/main.py
```

Open http://127.0.0.1:8000/docs to try the API.

## Run the tests

```bash
uv run pytest
```