# PaceDJ

PaceDJ is an AI running coach that plans a workout and builds a playlist matching the runner's cadence.

**Status:** early development. The API currently stores workouts in memory.

## Run locally

Requires [uv](https://docs.astral.sh/uv/) and [Docker](https://www.docker.com/).

```bash
cp .env.example .env
docker compose up -d --wait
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