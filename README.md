# PaceDJ

PaceDJ is an AI running coach that plans a workout and builds a playlist matching the runner's cadence.

**Status:** early development. The API stores workouts and songs in PostgreSQL and suggests songs for each part of a workout.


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