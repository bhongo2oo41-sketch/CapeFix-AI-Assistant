/**
 * Remembers the current conversation in the browser's localStorage, so a page
 * refresh doesn't lose the chat.
 *
 * localStorage only stores strings, so we convert to and from JSON. Data read
 * back is treated as untrusted (the user can edit it), so we check its shape.
 */

import type { ConversationSession } from '../types/chat'

const STORAGE_KEY = 'capefix.conversation'

export function loadSession(): ConversationSession | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const data: unknown = JSON.parse(raw)
    if (isSession(data)) return data
  } catch {
    // Corrupt JSON: fall through and start fresh.
  }
  clearSession()
  return null
}

export function saveSession(session: ConversationSession): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(session))
}

export function clearSession(): void {
  localStorage.removeItem(STORAGE_KEY)
}

/**
 * A *type guard*: if it returns true, TypeScript treats `value` as a
 * ConversationSession from then on.
 */
function isSession(value: unknown): value is ConversationSession {
  if (typeof value !== 'object' || value === null) return false
  const candidate = value as Record<string, unknown>
  return typeof candidate.id === 'string' && typeof candidate.token === 'string'
}
