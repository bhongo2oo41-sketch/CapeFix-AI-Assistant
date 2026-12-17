import { ChatWindow } from './components/chat/ChatWindow'

/** The root component: page layout. */
export default function App() {
  return (
    <div className="min-h-screen bg-slate-100">
      <header className="bg-white shadow-sm">
        <div className="mx-auto max-w-3xl px-4 py-4">
          <h1 className="text-xl font-bold text-blue-800">CapeFix Services</h1>
          <p className="text-sm text-slate-600">
            Plumbing · Electrical · Painting · General maintenance — Cape Town
          </p>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-6">
        <ChatWindow />
        <p className="mt-3 text-center text-xs text-slate-500">
          This assistant uses AI and can make mistakes. Please don’t share ID numbers or banking
          details.
        </p>
      </main>
    </div>
  )
}
