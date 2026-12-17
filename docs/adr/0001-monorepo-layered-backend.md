# 0001 – Monorepo with layered backend

**Status:** Accepted

## Context

The project has a React frontend and a FastAPI backend developed by one person.
We need a structure that is easy to navigate, keeps changes to both sides in
sync, and keeps the backend maintainable as AI features grow.

## Options

1. **Two repositories** (frontend, backend) — clean separation, but changes
   spanning both need two PRs and versions can drift.
2. **Monorepo** with `backend/` and `frontend/` folders — one history, one PR
   per feature, simpler for a single developer.

For the backend internals:

1. **Flat** (routes contain queries and AI calls) — fast to start, hard to test.
2. **Layered** (`api` → `services` → `repositories`, plus `ai`) — slightly more
   files, but each layer is testable in isolation.

## Decision

A **monorepo** with a **layered backend**.

## Consequences

- One pull request can deliver a full feature (API + UI).
- Business logic can be unit tested without HTTP or a real LLM.
- Slightly more boilerplate per feature, accepted for maintainability.
