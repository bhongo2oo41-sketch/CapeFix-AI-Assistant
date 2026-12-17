# 0005 – Synchronous database access

**Status:** Accepted

## Context

FastAPI supports both regular (`def`) and asynchronous (`async def`)
endpoints, and SQLAlchemy offers both a synchronous and an async API. We need
to choose one style for database access.

## Options

1. **Async SQLAlchemy** (`AsyncSession`, `async def` everywhere). Highest
   theoretical concurrency, but more complex: async session handling, lazy
   loading pitfalls, async test fixtures, and every caller must be async.
2. **Sync SQLAlchemy with `def` endpoints.** FastAPI automatically runs `def`
   endpoints in a thread pool, so slow I/O (database, OpenAI calls) does not
   block other requests.

## Decision

**Option 2 – synchronous SQLAlchemy and `def` endpoints.**

## Consequences

- Simpler code, simpler tests and better-documented patterns.
- Comfortably handles the load of a small business (thread pool of ~40
  concurrent requests by default).
- If load ever demands it, the repository layer isolates database code, so
  moving to async is a contained change.
- Never call blocking code from inside an `async def` endpoint; use `def`.
