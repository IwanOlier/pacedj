# 2. Use PostgreSQL

**Status:** accepted

## Context

Workouts were kept in memory and lost at every restart. PaceDJ needs durable storage. Later, the API and the audio workers will write at the same time, and the AI agent will search documents by similarity.

## Decision

Store data in PostgreSQL, running in Docker for development and tests. Manage tables with Alembic migrations.

## Alternatives

SQLite was considered. It needs no server and is excellent for a single-device app, but it allows only one writer at a time.

## Consequences

- Several processes can write at the same time.
- The pgvector extension can support the AI agent without adding another database.
- Docker is now required to develop and run the tests.