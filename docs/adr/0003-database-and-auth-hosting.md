# 0003 – Database and auth hosting

**Status:** Accepted

## Context

We need PostgreSQL with the pgvector extension, plus authentication for the
business owner. Development should be fast and free, and tests need a
database they can reset freely.

## Options

1. **Supabase for everything** (dev and prod) — one service, but tests would
   hit a shared remote database and development needs internet access.
2. **Local Postgres (Docker) for development and tests; Supabase in production**
   for both Postgres and Auth.

## Decision

**Option 2.** Locally we run the official `pgvector/pgvector` Docker image.
In production we use Supabase's managed Postgres (pgvector included) and
Supabase Auth.

## Consequences

- Tests run against a real Postgres + pgvector, fast and isolated.
- The backend connects via a single `DATABASE_URL`, so switching environments
  is a configuration change, not a code change.
- Auth is verified in the backend by validating Supabase-issued JWTs; locally
  we can use a Supabase project's auth or a test token strategy.
- Docker is required for local development.
