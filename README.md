# PaceDJ

PaceDJ is an AI running coach that plans a workout and builds a playlist matching the runner's cadence.

**Status:** early development. The API stores workouts and songs in PostgreSQL, finds the tempo of an audio file and suggests songs for each part of a workout.


## Example

A workout is made of segments, each with a duration and a target cadence in steps per minute. `GET /workouts/3/playlist` fills each segment with songs at the right tempo, as close as possible to its duration, without repeating a song:

```json
[
  {
    "segment": {"duration_sec": 600, "target_cadence_spm": 164},
    "songs": [
        {"title": "Slow Burn", "artist": "Nova", "bpm": 82, "duration_sec":300, "id": 1},
        {"title": "Low Tide", "artist": "Nova", "bpm": 164, "duration_sec": 290, "id": 4}
    ],
    "total_sec": 590
  }
]
```

Slow Burn fits a cadence of 164 because the runner takes two steps per beat. Songs are chosen with dynamic programming, which finds the total length closest to each segment.


## Tempo detection

`POST /songs/from-audio` finds the tempo of a recording and saves the song. A short-time Fourier transform and an autocorrelation turn the sound into 240 numbers, then a small neural network picks the tempo. The network is trained with PyTorch but runs with NumPy, so PyTorch is not installed in production.

On 1,000 rhythms made with drums and patterns that the network never saw during training:

| Detector | Exact tempo (within 4%) | Half or double accepted |
| --- | --- | --- |
| Rules only | 49.5% | 85.9% |
| Neural network | 85.8% | 100.0% |

Compared with [librosa](https://librosa.org/) on 29 generated metronomes with background noise, from 60 to 200 BPM:

| Detector | Exact tempo (within 4%) | Half or double accepted |
| --- | --- | --- |
| Rules only | 19/29 | 29/29 |
| Neural network | 27/29 | 29/29 |
| librosa | 24/29 | 29/29 |

All test rhythms are generated, without vocals, melodies or tempo changes, so real songs will score lower. Recordings without a clear beat are rejected instead of getting a wrong tempo.

To reproduce the results:

```bash
uv run python scripts/make_rhythms.py
uv run --group train python scripts/train_tempo.py
uv run python scripts/evaluate_tempo.py
uv run --group bench python scripts/benchmark_tempo.py
```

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