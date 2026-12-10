# 3. Store workout segments in their own table

**Status:** accepted

## Context

An interval workout has several parts, each with its own duration and cadence. The first version stored a single duration and cadence per workout.

## Decision

Store each part as a row in a `segments` table, linked to its workout by a foreign key and ordered by position.

## Alternatives

A JSON column in `workouts` was considered. It needs one table and no join, and a workout is always read as a whole.

## Consequences

- PostgreSQL checks every duration and prevents segments without a workout.
- Statistics stay simple SQL queries.
- Lists must load segments in one query to avoid the N+1 problem. A test counts the queries.
- The API format changed, and existing workouts had to be migrated.