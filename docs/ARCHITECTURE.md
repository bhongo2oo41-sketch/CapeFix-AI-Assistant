# Architecture

This document describes the overall design of CapeFix AI Assistant. Individual
decisions, with their reasoning and trade-offs, are recorded in [`adr/`](adr/).

## 1. System overview

```
┌──────────────────────────┐        ┌──────────────────────────────────────────┐
│  React + TS + Tailwind   │        │              FastAPI backend             │
│                          │ HTTPS  │                                          │
│  • Public chat widget    │──────▶ │  api/ (routers)   → REST endpoints       │
│    (customers, no login) │  JSON  │      │                                   │
│  • Owner dashboard       │◀────── │  services/        → business logic       │
│    (Supabase login)      │        │      │             │                     │
└────────────┬─────────────┘        │  repositories/    ai/                    │
             │ login                │  (SQLAlchemy)     ├─ llm client          │
             ▼                      │      │            ├─ rag (retrieval)     │
     ┌───────────────┐  JWT verify  │      │            ├─ tools (functions)   │
     │ Supabase Auth │◀──────────── │      │            └─ prompts             │
     └───────────────┘              └──────┼───────────────────┬───────────────┘
                                           ▼                   ▼
                                ┌────────────────────┐    ┌──────────┐
                                │ PostgreSQL +       │    │ OpenAI   │
                                │ pgvector           │    │ API      │
                                └────────────────────┘    └──────────┘
```

### Communication rules

- The **frontend only talks to the FastAPI backend.** OpenAI keys and database
  credentials never reach the browser.
- The one exception is **login**: the frontend authenticates directly with
  Supabase Auth, receives a JWT, and sends it as `Authorization: Bearer <token>`
  to the backend, which verifies it.
- **Customers** chat anonymously using a conversation session token.
  **The owner** must be authenticated to access `/api/v1/admin/*` endpoints.

## 2. Backend layers

| Layer           | Responsibility                                        | Knows about HTTP? | Knows about SQL? |
|-----------------|-------------------------------------------------------|-------------------|------------------|
| `api/`          | Routing, request/response validation (Pydantic)       | Yes               | No               |
| `services/`     | Business rules, orchestration                         | No                | No               |
| `repositories/` | Database queries (SQLAlchemy)                         | No                | Yes              |
| `ai/`           | OpenAI client, prompts, RAG retrieval, tool handlers  | No                | No (uses repos)  |

Each layer depends only on the layers below it, so business logic can be unit
tested without HTTP, and the AI can be tested with a fake LLM client.

## 3. Message handling (AI flow)

See [ADR 0002](adr/0002-hybrid-agent-for-chat.md). In short:

1. A customer message arrives at `POST /api/v1/conversations/{id}/messages`.
2. The message is stored.
3. The **agent loop** calls the LLM with the conversation history, a system
   prompt and a set of tools:
   - `search_knowledge_base` → RAG over business documents
   - `create_or_update_lead` → captures customer details
   - `request_appointment` → records a preferred date/time
   - `escalate_to_human` → flags the conversation for the owner
4. Tool arguments are **validated by Pydantic on the server** before any
   database write. The LLM never writes to the database directly.
5. Separate, cheap **structured-output calls** classify intent and summarise
   the conversation; results are stored for analytics.

## 4. Data model (draft)

| Table                  | Purpose                                                   |
|------------------------|-----------------------------------------------------------|
| `customers`            | Name, phone, email, suburb (filled in progressively)       |
| `conversations`        | Customer, status (active/escalated/closed), intent, summary|
| `messages`             | Role, content, tool calls, token usage                     |
| `leads`                | Service type, description, status, follow-up date          |
| `appointment_requests` | Preferred date/time window, address, status                |
| `escalations`          | Reason, created/resolved timestamps                        |
| `kb_documents`         | Source business documents (FAQs, pricing, policies)        |
| `kb_chunks`            | Text chunks + `embedding vector(1536)` for similarity search |

Schema changes are managed with **Alembic** migrations.

## 5. Cross-cutting concerns

- **Configuration:** environment variables, loaded and validated at startup.
- **Validation:** Pydantic models on every request body and every tool call.
- **Security:** CORS restricted to the frontend origin, rate limiting on the
  public chat endpoint, admin routes protected by JWT, retrieved/LLM content
  treated as untrusted (prompt-injection defence).
- **Privacy (POPIA):** collect only what is needed, inform customers how data
  is used, restrict access to personal data.
- **Testing:** pytest (unit + integration against a real test database);
  Vitest for the frontend. OpenAI calls are faked in tests.
