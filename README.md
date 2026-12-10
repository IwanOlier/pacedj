# PaceDJ

PaceDJ is an AI running coach that plans a workout and builds a playlist matching the runner's cadence.

**Status:** early development. The API stores workouts in PostgreSQL.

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