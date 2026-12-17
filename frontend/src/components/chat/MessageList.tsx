import { useEffect, useRef } from 'react'

import type { Message } from '../../types/chat'
import { MessageBubble } from './MessageBubble'

export const WELCOME_MESSAGE =
  "Hi there! 👋 I'm the CapeFix virtual assistant. How can we help with your home today? " +
  'We do plumbing, electrical repairs, painting and general maintenance.'

interface MessageListProps {
  messages: Message[]
  isTyping: boolean
}

export function MessageList({ messages, isTyping }: MessageListProps) {
  // A ref gives direct access to a DOM element, here an invisible marker
  // at the bottom of the list that we scroll into view.
  const bottomRef = useRef<HTMLDivElement>(null)

  // Runs after every render where the number of messages or typing state changed.
  useEffect(() => {
    bottomRef.current?.scrollIntoView?.({ behavior: 'smooth' })
  }, [messages.length, isTyping])

  return (
    // aria-live: screen readers announce new messages as they appear.
    <div className="flex-1 space-y-3 overflow-y-auto p-4" aria-live="polite">
      {/* The greeting is shown in the UI only; it isn't stored or sent to the AI. */}
      <MessageBubble message={{ role: 'assistant', content: WELCOME_MESSAGE }} />

      {/* Rendering a list: each item needs a unique, stable `key`. */}
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} />
      ))}

      {isTyping && (
        <p className="text-sm text-slate-500 italic" role="status">
          CapeFix Assistant is typing…
        </p>
      )}
      <div ref={bottomRef} />
    </div>
  )
}
