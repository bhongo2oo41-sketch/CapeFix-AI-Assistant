import { useChat } from '../../hooks/useChat'
import { MessageInput } from './MessageInput'
import { MessageList } from './MessageList'

/**
 * The complete chat box. It gets everything from `useChat` and passes pieces
 * down to child components as props. Data flows down; events (onSend) flow up.
 */
export function ChatWindow() {
  const { messages, status, error, limitReached, sendMessage, startNewConversation } = useChat()

  return (
    <section
      aria-label="Chat with CapeFix"
      className="flex h-[75vh] min-h-[28rem] flex-col overflow-hidden rounded-2xl bg-white shadow-lg ring-1 ring-slate-200"
    >
      <header className="flex items-center justify-between bg-blue-700 px-4 py-3 text-white">
        <div>
          <h2 className="font-semibold">CapeFix Assistant</h2>
          <p className="text-xs text-blue-100">Usually replies instantly</p>
        </div>
        <button
          type="button"
          onClick={startNewConversation}
          className="rounded-lg px-3 py-1 text-xs font-medium ring-1 ring-white/50 hover:bg-white/10"
        >
          New chat
        </button>
      </header>

      {status === 'loading' ? (
        <p className="flex-1 p-4 text-sm text-slate-500" role="status">
          Loading your conversation…
        </p>
      ) : (
        <MessageList messages={messages} isTyping={status === 'sending'} />
      )}

      {error && (
        <div role="alert" className="mx-3 mb-2 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
          {limitReached && (
            <button
              type="button"
              onClick={startNewConversation}
              className="ml-2 font-semibold underline"
            >
              Start a new conversation
            </button>
          )}
        </div>
      )}

      <MessageInput onSend={sendMessage} disabled={status !== 'idle' || limitReached} />
    </section>
  )
}
