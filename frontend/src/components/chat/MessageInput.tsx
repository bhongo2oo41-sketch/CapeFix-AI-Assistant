import { useState } from 'react'
import type { FormEvent, KeyboardEvent } from 'react'

/** Must match MAX_MESSAGE_LENGTH in backend/app/schemas/chat.py. */
export const MAX_MESSAGE_LENGTH = 2000
const SHOW_COUNTER_BELOW = 200

interface MessageInputProps {
  onSend: (content: string) => Promise<boolean>
  disabled?: boolean
}

export function MessageInput({ onSend, disabled = false }: MessageInputProps) {
  // A "controlled input": React state is the single source of truth for the text.
  const [draft, setDraft] = useState('')

  const canSend = !disabled && draft.trim().length > 0
  const remaining = MAX_MESSAGE_LENGTH - draft.length

  async function submit() {
    if (!canSend) return
    const text = draft
    setDraft('') // Clear straight away so the UI feels fast
    const accepted = await onSend(text)
    // If sending failed, give the text back, unless the customer has started typing again.
    if (!accepted) setDraft((current) => current || text)
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault() // Stop the browser's default full-page form submit
    void submit()
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    // Enter sends; Shift+Enter inserts a new line.
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      void submit()
    }
  }

  return (
    <form onSubmit={handleSubmit} className="border-t border-slate-200 p-3">
      <div className="flex items-end gap-2">
        <label htmlFor="chat-message" className="sr-only">
          Type your message
        </label>
        <textarea
          id="chat-message"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={handleKeyDown}
          maxLength={MAX_MESSAGE_LENGTH}
          rows={2}
          placeholder="Type your message…"
          className="flex-1 resize-none rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-blue-600 focus:ring-2 focus:ring-blue-200 focus:outline-none"
        />
        <button
          type="submit"
          disabled={!canSend}
          className="rounded-xl bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:cursor-not-allowed disabled:bg-slate-300"
        >
          Send
        </button>
      </div>
      {remaining <= SHOW_COUNTER_BELOW && (
        <p className="mt-1 text-right text-xs text-slate-500">{remaining} characters left</p>
      )}
    </form>
  )
}
