# 1. Use a modular monolith

**Status:** accepted

## Context

PaceDJ is built by one developer and has no users yet. It will include an API, a playlist engine, an AI agent and audio analysis. Audio analysis is slow compared to a normal API request.

## Decision

Keep all the code in one repository and one application, split into modules with clear roles. Audio analysis will run in separate worker processes, so the API can respond while songs are being processed.

## Alternatives

Microservices were rejected. They would add network calls, separate deployments and more failure modes, with no benefit for a single developer.

## Consequences

- Running, testing and deploying the project stays simple.
- Modules must stay independent, since nothing but discipline keeps them apart.
- All API modules scale together. If one needs far more resources, it may have to become a separate service.