/**
 * `useChat`: all chat state and logic in one custom hook.
 *
 * A custom hook is a function whose name starts with "use" and which calls
 * other hooks (useState, useEffect ...). It lets components stay simple:
 * they call `useChat()` and just display what it returns, much like a
 * service class on the backend.
 */

import { useCallback, useEffect, useRef, useState } from 'react'

import { listMessages, sendMessage as postMessage, startConversation } from '../api/chat'
import { ApiError } from '../api/client'
import { clearSession, loadSession, saveSession } from '../lib/conversationStorage'
import type { ConversationSession, Message } from '../types/chat'

/** 'loading' = fetching history, 'sending' = waiting for the assistant's reply. */
export type ChatStatus = 'loading' | 'idle' | 'sending'

export interface UseChatResult {
  messages: Message[]
  status: ChatStatus
  error: string | null
  limitReached: boolean
  /** Resolves to true if the message is now part of the conversation. */
  sendMessage: (content: string) => Promise<boolean>
  startNewConversation: () => void
}

export function useChat(): UseChatResult {
  // useState: values that, when changed, make React re-render the component.
  const [messages, setMessages] = useState<Message[]>([])
  const [status, setStatus] = useState<ChatStatus>(() => (loadSession() ? 'loading' : 'idle'))
  const [error, setError] = useState<string | null>(null)
  const [limitReached, setLimitReached] = useState(false)

  // useRef: a value that persists between renders but does NOT trigger a
  // re-render when changed. The session is needed by our logic, not shown on screen.
  const sessionRef = useRef<ConversationSession | null>(null)

  // useEffect with [] runs once after the first render: restore a saved conversation.
  useEffect(() => {
    const session = loadSession()
    sessionRef.current = session
    if (!session) return

    // If the component unmounts before the request finishes, ignore the result.
    let cancelled = false
    listMessages(session)
      .then((history) => {
        if (!cancelled) setMessages(history)
      })
      .catch((err: unknown) => {
        if (cancelled) return
        if (err instanceof ApiError && err.status === 404) {
          forgetSession(sessionRef) // Unknown or expired: silently start fresh
        } else {
          setError(toUserMessage(err))
        }
      })
      .finally(() => {
        if (!cancelled) setStatus('idle')
      })

    return () => {
      cancelled = true // Cleanup function: runs on unmount
    }
  }, [])

  const sendMessage = useCallback(
    async (content: string): Promise<boolean> => {
      const text = content.trim()
      if (!text || status !== 'idle') return false

      setError(null)
      setStatus('sending')

      // "Optimistic update": show the customer's message immediately instead of
      // waiting for the server. It is replaced by the stored version on success.
      const optimistic: Message = {
        id: `local-${crypto.randomUUID()}`,
        role: 'user',
        content: text,
        created_at: new Date().toISOString(),
      }
      setMessages((previous) => [...previous, optimistic])

      try {
        // Start a conversation only when the customer actually sends something,
        // so simply visiting the page doesn't create database rows.
        const session = sessionRef.current ?? (await createSession(sessionRef))
        const { user_message, assistant_message } = await postMessage(session, text)
        setMessages((previous) => [
          ...previous.filter((message) => message.id !== optimistic.id),
          user_message,
          assistant_message,
        ])
        return true
      } catch (err) {
        const httpStatus = err instanceof ApiError ? err.status : null
        // 503: the server saved the customer's message but the AI failed, so keep it.
        const keptByServer = httpStatus === 503
        if (!keptByServer) {
          setMessages((previous) => previous.filter((message) => message.id !== optimistic.id))
        }
        if (httpStatus === 409) setLimitReached(true)
        if (httpStatus === 404) forgetSession(sessionRef)
        setError(toUserMessage(err))
        return keptByServer
      } finally {
        setStatus('idle')
      }
    },
    [status],
  )

  const startNewConversation = useCallback(() => {
    forgetSession(sessionRef)
    setMessages([])
    setError(null)
    setLimitReached(false)
  }, [])

  return { messages, status, error, limitReached, sendMessage, startNewConversation }
}

// --- Helpers (plain functions; no React state of their own) --------------------

type SessionRef = { current: ConversationSession | null }

async function createSession(sessionRef: SessionRef): Promise<ConversationSession> {
  const created = await startConversation()
  const session = { id: created.id, token: created.token }
  saveSession(session)
  sessionRef.current = session
  return session
}

function forgetSession(sessionRef: SessionRef): void {
  clearSession()
  sessionRef.current = null
}

function toUserMessage(err: unknown): string {
  if (err instanceof ApiError) {
    if (err.status === 404) {
      return 'Your previous conversation has expired. Please send your message again.'
    }
    return err.message // The backend's messages are written for customers.
  }
  return 'Something went wrong. Please try again.'
}
