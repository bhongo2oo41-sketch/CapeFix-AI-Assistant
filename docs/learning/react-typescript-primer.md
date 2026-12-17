# React + TypeScript primer (using the CapeFix chat)

This guide explains the concepts used in `frontend/`, using our own code as the
examples. Read it with the files open side by side.

---

## 1. The big picture

| Backend (Python)                 | Frontend (TypeScript)                       |
|----------------------------------|---------------------------------------------|
| `pyproject.toml` + `pip`         | `package.json` + `npm`                      |
| `.venv/`                         | `node_modules/`                             |
| `uvicorn app.main:app --reload`  | `npm run dev` (Vite)                        |
| Pydantic models (`schemas/`)     | TypeScript interfaces (`src/types/`)        |
| `services/` (business logic)     | Custom hooks (`src/hooks/useChat.ts`)       |
| Routers return JSON              | Components return UI (`src/components/`)    |
| pytest                           | Vitest + React Testing Library              |
| ruff                             | oxlint + `tsc` (type checker)               |

**How the app starts:** `index.html` loads `src/main.tsx`, which renders the
`<App />` component into `<div id="root">`. From then on React controls the page.

**How data flows:**

```
ChatWindow  ──uses──▶  useChat (state + logic)  ──calls──▶  api/chat.ts  ──▶  api/client.ts  ──fetch──▶  FastAPI
    │
    ├── MessageList  ──▶  MessageBubble (one per message)
    └── MessageInput  ──onSend──▶ (back up to useChat)
```

---

## 2. TypeScript essentials

TypeScript is JavaScript with **types**. The compiler checks your code before
it runs, then **removes all types**. The browser only ever runs plain JavaScript.

> ⚠️ **Key difference from Pydantic:** TypeScript types do **not** validate data
> at runtime. If the server sent `{"id": 123}`, nothing would stop it. That's why
> the backend validates everything, and why we check data read from
> `localStorage` by hand (see `isSession` in `src/lib/conversationStorage.ts`).

### Interfaces: the shape of an object (`src/types/chat.ts`)

```ts
export interface Message {
  id: string
  role: MessageRole
  content: string
  created_at: string
}
```

### Union types: "one of these exact values"

```ts
export type MessageRole = 'user' | 'assistant'
```
Assigning `'admin'` to a `MessageRole` is a compile error. It's like a Python
`Literal["user", "assistant"]`.

### Generics: types as parameters (`src/api/client.ts`)

```ts
export async function apiRequest<T>(path: string, ...): Promise<T>
// The caller fills in T:
apiRequest<MessageList>('/conversations/...')   // returns Promise<MessageList>
```

### `unknown` vs `any`

- `any` switches type checking **off**. Avoid it.
- `unknown` means "could be anything; prove what it is before using it". We use it
  for errors (`catch (err: unknown)`) and parsed JSON.

### Type guards: narrowing `unknown` safely

```ts
function isSession(value: unknown): value is ConversationSession { ... }
if (isSession(data)) return data   // TypeScript now knows data's type
```

### `async` / `await` and `Promise`

These work just like in Python: a `Promise<T>` is a value that arrives later,
and `await` waits for it.

---

## 3. Components and JSX

A **component** is a function that returns UI. The HTML-like syntax is **JSX**.

```tsx
export function MessageBubble({ message }: MessageBubbleProps) {
  const isCustomer = message.role === 'user'
  return (
    <div className={isCustomer ? 'justify-end' : 'justify-start'}>
      {message.content}
    </div>
  )
}
```

JSX rules worth knowing:
- `className`, not `class` (`class` is a reserved word in JavaScript).
- `{ ... }` inserts any JavaScript expression.
- **Conditional rendering:** `{isTyping && <p>typing…</p>}` renders the `<p>` only when `isTyping` is true.
- **Lists:** `messages.map(m => <MessageBubble key={m.id} message={m} />)`.
  Each item needs a unique `key` so React can tell items apart when the list changes.
- React **escapes** text automatically, so a customer typing `<script>` can't inject HTML.

---

## 4. Props: data down, events up

**Props** are a component's inputs, typed with an interface:

```tsx
interface MessageInputProps {
  onSend: (content: string) => Promise<boolean>   // a function passed in
  disabled?: boolean                               // ? = optional
}
```

`ChatWindow` passes data **down** (`messages={messages}`) and functions **down**
(`onSend={sendMessage}`). A child reports events back **up** by calling those
functions. Children never change their parent's data directly.

---

## 5. State: `useState`

State is data that, **when it changes, makes React re-render** the component.

```tsx
const [draft, setDraft] = useState('')   // current value + setter
setDraft('hello')                        // triggers a re-render
```

Two rules:

1. **Never mutate state; replace it.** Create a new array instead of using `push`:
   ```ts
   setMessages((previous) => [...previous, optimistic])   // ... = spread (copy) items
   ```
   React detects changes by checking whether the value is a *new* object.
2. **Use the function form** (`previous => ...`) when the new value depends on
   the old one. React may batch updates, so `messages` in your closure can be stale.

**Controlled inputs** (`MessageInput.tsx`): the textarea's `value` comes from state, and
`onChange` updates the state. React state is the single source of truth.

---

## 6. Effects and refs: `useEffect`, `useRef`

**`useEffect`** runs code *after* React renders. It's for side effects such as
fetching data or scrolling.

```ts
useEffect(() => {
  // runs after the first render (because of the empty [] below)
  listMessages(session).then(...)
  return () => { cancelled = true }   // cleanup: runs when the component unmounts
}, [])   // dependency array: re-run when these values change; [] = once
```

In development, React's `StrictMode` deliberately runs effects **twice** to
expose missing cleanup. The `cancelled` flag in `useChat` handles exactly that.

**`useRef`** holds a value that survives re-renders **without** causing one:
- `sessionRef` in `useChat`: logic needs the session, but the screen doesn't.
- `bottomRef` in `MessageList`: a handle to a real DOM element, so we can scroll to it.

---

## 7. Custom hooks: `useChat`

A custom hook is a function starting with `use` that calls other hooks. It is
the frontend's version of a **service layer**: all chat logic lives in
`useChat`, and `ChatWindow` just displays what it returns.

Patterns inside `useChat` worth studying:
- **Optimistic update:** show the customer's message immediately; replace it with
  the server's copy on success; remove it on failure.
- **Lazy creation:** the conversation is only created on the first message, so
  page visits don't create database rows.
- **Error mapping:** HTTP status → customer-friendly behaviour (503 keeps the
  message, 409 offers a new chat, 404 silently starts fresh).

---

## 8. Tailwind CSS

Instead of writing CSS files, you combine small utility classes:

```html
<div class="rounded-2xl bg-blue-700 px-4 py-2 text-white">
```
= rounded corners, blue background, horizontal padding 1rem, vertical 0.5rem, white text.

- Responsive: `md:px-8` applies from medium screens up.
- States: `hover:bg-blue-800`, `disabled:bg-slate-300`, `focus:ring-2`.
- `sr-only`: hidden visually but read by screen readers (accessibility).

Docs: <https://tailwindcss.com/docs>

---

## 9. Testing with React Testing Library

The philosophy: **test what the user sees and does**, not internal details.

```tsx
render(<ChatWindow />)
await user.type(screen.getByLabelText('Type your message'), 'Hello{Enter}')
expect(await screen.findByText('Sorry to hear that!')).toBeInTheDocument()
```

- Find elements by **role** or **label**, the way a user (or screen reader) would.
  That also nudges you towards accessible markup.
- `getBy…` fails if the element is missing; `queryBy…` returns `null`; `findBy…` waits (async).
- `vi.mock('../../api/chat')` replaces the API module with fakes. It's the same idea as
  `FakeLLMClient` on the backend.

---

## 10. Practice exercises

Try these yourself on a branch. Each one touches a different concept.

1. **Props + formatting:** show the time under each bubble (e.g. "08:30") using
   `new Date(message.created_at).toLocaleTimeString('en-ZA', { hour: '2-digit', minute: '2-digit' })`.
2. **State:** add a "Copy" button to assistant messages that shows "Copied!" for 2 seconds
   (`navigator.clipboard.writeText`, `useState`, `setTimeout`).
3. **Conditional rendering:** when the chat is empty, show 3 suggestion buttons
   ("I have a leak", "I need an electrician", "Painting quote") that send that text.
4. **Testing:** write a test for exercise 3 in `ChatWindow.test.tsx`.

Ask for a code review on your pull request when you're done.
