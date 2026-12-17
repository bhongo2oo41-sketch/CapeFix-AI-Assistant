# CapeFix Frontend (React + TypeScript)

The customer-facing chat UI. New to React or TypeScript? Start with the
[React + TypeScript primer](../docs/learning/react-typescript-primer.md).

## Prerequisites

- **Node.js LTS** (v22 or newer): <https://nodejs.org>. Check with `node --version`.
- The backend running on port 8000 (see [`backend/README.md`](../backend/README.md)).

## Setup and run

```bash
cd frontend
npm install        # first time only (like pip install)
npm run dev        # http://localhost:5173
```

During development, Vite forwards `/api/*` requests to `http://localhost:8000`
(see `vite.config.ts`), so the frontend and backend work together without
any CORS configuration.

## Scripts

| Command              | What it does                                  |
|----------------------|-----------------------------------------------|
| `npm run dev`        | Dev server with instant reload                |
| `npm test`           | Run tests once (Vitest)                       |
| `npm run test:watch` | Re-run tests as you edit                      |
| `npm run typecheck`  | TypeScript type checking                      |
| `npm run lint`       | Lint with oxlint                              |
| `npm run build`      | Production build into `dist/`                 |

## Configuration

See `.env.example`. Only `VITE_`-prefixed variables reach the browser, so
**never put secrets in frontend env files**. Everything in them is public.

## Structure

```
src/
├── main.tsx                 # Entry point: renders <App /> into index.html
├── App.tsx                  # Page layout
├── types/chat.ts            # Types mirroring the backend's API schemas
├── api/
│   ├── client.ts            # fetch wrapper: headers, JSON, ApiError
│   └── chat.ts              # One function per chat endpoint
├── lib/conversationStorage.ts  # Remembers the conversation in localStorage
├── hooks/useChat.ts         # All chat state and logic
├── components/chat/         # ChatWindow, MessageList, MessageBubble, MessageInput
└── test/setup.ts            # Test setup (jest-dom matchers, cleanup)
```
