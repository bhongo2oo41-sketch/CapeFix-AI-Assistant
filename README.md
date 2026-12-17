# CapeFix AI Assistant

An AI-powered business operations assistant for **CapeFix Services**, a fictional
home maintenance company in Cape Town, South Africa (plumbing, electrical
repairs, painting and general maintenance).

The assistant chats with customers, answers questions from the business's own
knowledge base, captures leads and appointment requests, escalates complicated
enquiries to a human, and gives the owner a dashboard of business performance.

> **Status:** 🚧 In active development. See the [roadmap](#roadmap).

![CapeFix chat UI](docs/images/chat-ui.png)

## Features (planned)

1. AI-powered customer chatbot
2. Customer intent classification
3. Customer information extraction
4. Automated lead creation
5. Knowledge-base answers using Retrieval-Augmented Generation (RAG)
6. Appointment request management
7. AI-generated conversation summaries
8. Business analytics dashboard
9. Human escalation for complicated enquiries

## Tech stack

| Layer    | Technology                                             |
|----------|--------------------------------------------------------|
| Frontend | React, TypeScript, Tailwind CSS (Vite)                 |
| Backend  | Python, FastAPI, Pydantic                              |
| Database | PostgreSQL, SQLAlchemy, Alembic, pgvector              |
| AI       | OpenAI API — chat, embeddings, function calling        |
| Auth     | Supabase Auth (JWT)                                    |
| Tooling  | Git & GitHub, Docker (local database), pytest, Vitest  |

## Repository structure

```
capefix-ai-assistant/
├── backend/            # FastAPI application  → see backend/README.md
├── frontend/           # React + TypeScript app → see frontend/README.md
├── infra/db/init/      # Local database init scripts
├── docker-compose.yml  # Local PostgreSQL + pgvector
└── docs/
    ├── ARCHITECTURE.md   # System design overview
    ├── adr/              # Architecture Decision Records
    └── learning/         # Learning guides (React + TypeScript primer)
```

## Roadmap

- [x] **Phase 0** – Foundations: repository, conventions, architecture docs
- [x] **Phase 1** – Backend skeleton: FastAPI, config, database, migrations, tests
- [x] **Phase 2** – Basic chat: conversations API + simple React chat UI
- [ ] **Phase 3** – Knowledge base & RAG with pgvector
- [ ] **Phase 4** – AI tools: intent, extraction, leads, appointment requests
- [ ] **Phase 5** – Human escalation & conversation summaries
- [ ] **Phase 6** – Supabase Auth & owner dashboard
- [ ] **Phase 7** – Business analytics
- [ ] **Phase 8** – Hardening, CI/CD & deployment

## Development workflow

- **Branches:** `main` is always working. Each feature is built on its own
  branch (e.g. `feature/backend-skeleton`) and merged via a pull request.
- **Commits:** [Conventional Commits](https://www.conventionalcommits.org/)
  style, e.g. `feat(chat): add conversation endpoint`, `docs: update README`.
- **Secrets:** credentials live in `.env` files, which are git-ignored. Each
  app provides a `.env.example` listing the variables it needs.

## Getting started

- **Backend:** see [`backend/README.md`](backend/README.md)
- **Frontend:** see [`frontend/README.md`](frontend/README.md)

## Privacy

The assistant stores personal information (names, phone numbers, addresses).
It is designed with South Africa's **Protection of Personal Information Act
(POPIA)** in mind: data minimisation, customer consent messaging and
restricted access to personal data.
