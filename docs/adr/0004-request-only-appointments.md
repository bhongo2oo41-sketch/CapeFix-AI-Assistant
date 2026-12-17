# 0004 – Request-only appointments

**Status:** Accepted

## Context

Customers want to book work. Real-time slot booking requires availability
calendars, technician schedules, double-booking prevention and time-zone
handling — a large amount of work with little relevance to the AI goals of
this project.

## Options

1. **Real slot booking** with availability management.
2. **Appointment requests** — the AI captures a preferred date and time window;
   the owner confirms, reschedules or cancels from the dashboard.

## Decision

**Option 2.** Status flow: `requested` → `confirmed` | `cancelled`.

## Consequences

- Much simpler data model and fewer failure modes.
- Matches how many small trade businesses actually work (they call back to
  confirm).
- The design leaves room to add slot booking later without breaking the API.
