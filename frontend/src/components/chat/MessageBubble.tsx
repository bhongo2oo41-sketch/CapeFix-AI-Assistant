import type { Message } from '../../types/chat'

/** Props are a component's inputs, like a function's parameters. */
interface MessageBubbleProps {
  message: Pick<Message, 'role' | 'content'> // Only the fields this component uses
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isCustomer = message.role === 'user'

  return (
    <div className={`flex ${isCustomer ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-2 text-sm leading-relaxed whitespace-pre-wrap ${
          isCustomer
            ? 'rounded-br-sm bg-blue-700 text-white'
            : 'rounded-bl-sm bg-slate-100 text-slate-800'
        }`}
      >
        {/* Screen readers announce who is speaking; it's visually hidden. */}
        <span className="sr-only">{isCustomer ? 'You said: ' : 'CapeFix Assistant said: '}</span>
        {/* React escapes text automatically, so message content can't inject HTML. */}
        {message.content}
      </div>
    </div>
  )
}
