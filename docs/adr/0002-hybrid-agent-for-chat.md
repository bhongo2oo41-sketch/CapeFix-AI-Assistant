# 0002 – Hybrid agent for chat handling

**Status:** Accepted

## Context

Each customer message may need several things: answering from the knowledge
base, capturing contact details, creating a lead or appointment request, or
escalating. We also need intent and summary data stored for analytics.

## Options

1. **Fixed pipeline** — separate LLM calls for classify → extract → retrieve →
   respond. Predictable but slow, expensive and conversationally rigid.
2. **Agent with tools** — one model call with function-calling tools; the model
   decides which tools to use. Natural and efficient, but less predictable.
3. **Hybrid** — an agent with tools for the conversation, plus separate small
   structured-output calls for intent classification and summarisation.

## Decision

**Hybrid (option 3).**

## Consequences

- Conversations feel natural; tools are only called when needed.
- Intent and summary are produced in a consistent, schema-validated format,
  which makes analytics reliable.
- Every tool call's arguments are validated server-side (Pydantic) before any
  side effect, so a misbehaving model cannot write invalid data.
- The agent loop needs a maximum-iterations guard and good tests with a fake
  LLM client.
