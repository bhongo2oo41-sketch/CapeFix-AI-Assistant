/**
 * TypeScript types that mirror the backend's Pydantic schemas
 * (backend/app/schemas/chat.py).
 *
 * IMPORTANT: unlike Pydantic, these types only exist while you write code.
 * TypeScript removes them when it compiles to JavaScript, so they do NOT check
 * data at runtime. That's why the backend must always validate input itself.
 */

/** A union type: the value must be exactly one of these strings. */
export type MessageRole = 'user' | 'assistant'

export interface Message {
  id: string
  role: MessageRole
  content: string
  created_at: string // ISO 8601 date string, e.g. "2026-12-17T08:30:00Z"
}

/** Returned by POST /conversations. */
export interface ConversationCreated {
  id: string
  token: string
  status: 'active' | 'closed'
  created_at: string
}

/** Returned by GET /conversations/{id}/messages. */
export interface MessageList {
  messages: Message[]
}

/** Returned by POST /conversations/{id}/messages. */
export interface MessageExchange {
  user_message: Message
  assistant_message: Message
}

/** What the browser remembers so a conversation survives a page refresh. */
export interface ConversationSession {
  id: string
  token: string
}
