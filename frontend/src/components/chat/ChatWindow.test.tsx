/**
 * Tests for the whole chat: ChatWindow + useChat + storage, with the API mocked.
 * We test behaviour the customer sees, not implementation details.
 */

import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as chatApi from '../../api/chat'
import { ApiError } from '../../api/client'
import { loadSession, saveSession } from '../../lib/conversationStorage'
import type { Message } from '../../types/chat'
import { ChatWindow } from './ChatWindow'
import { WELCOME_MESSAGE } from './MessageList'

// Replace every function in api/chat with a mock we control per test.
vi.mock('../../api/chat')
const api = vi.mocked(chatApi)

const SESSION = { id: 'conv-1', token: 'token-1' }

function message(role: Message['role'], content: string, id = crypto.randomUUID()): Message {
  return { id, role, content, created_at: '2026-12-17T08:00:00Z' }
}

async function typeAndSend(text: string) {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Type your message'), `${text}{Enter}`)
  return user
}

beforeEach(() => {
  vi.resetAllMocks()
  api.startConversation.mockResolvedValue({
    ...SESSION,
    status: 'active',
    created_at: '2026-12-17T08:00:00Z',
  })
})

describe('ChatWindow', () => {
  it('shows the welcome message and creates no conversation until the first message', () => {
    render(<ChatWindow />)

    expect(screen.getByText(WELCOME_MESSAGE)).toBeInTheDocument()
    expect(api.startConversation).not.toHaveBeenCalled()
  })

  it('starts a conversation on first message, shows the reply and remembers the session', async () => {
    api.sendMessage.mockResolvedValue({
      user_message: message('user', 'My tap is leaking'),
      assistant_message: message('assistant', 'Sorry to hear that! Which tap is it?'),
    })
    render(<ChatWindow />)

    await typeAndSend('My tap is leaking')

    expect(await screen.findByText('Sorry to hear that! Which tap is it?')).toBeInTheDocument()
    expect(screen.getByText('My tap is leaking')).toBeInTheDocument()
    expect(api.startConversation).toHaveBeenCalledTimes(1)
    expect(api.sendMessage).toHaveBeenCalledWith(SESSION, 'My tap is leaking')
    expect(loadSession()).toEqual(SESSION)
  })

  it('restores a saved conversation after a page refresh', async () => {
    saveSession(SESSION)
    api.listMessages.mockResolvedValue([
      message('user', 'Do you paint houses?'),
      message('assistant', 'Yes, we do interior and exterior painting.'),
    ])

    render(<ChatWindow />)

    expect(screen.getByText('Loading your conversation…')).toBeInTheDocument()
    expect(
      await screen.findByText('Yes, we do interior and exterior painting.'),
    ).toBeInTheDocument()
    expect(api.listMessages).toHaveBeenCalledWith(SESSION)
  })

  it('silently starts fresh if the saved conversation no longer exists', async () => {
    saveSession(SESSION)
    api.listMessages.mockRejectedValue(new ApiError(404, 'Conversation not found.'))

    render(<ChatWindow />)

    await waitFor(() => expect(loadSession()).toBeNull())
    expect(screen.getByText(WELCOME_MESSAGE)).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('keeps the customer message and shows an error when the assistant is unavailable', async () => {
    api.sendMessage.mockRejectedValue(
      new ApiError(503, 'The assistant is temporarily unavailable. Please try again in a moment.'),
    )
    render(<ChatWindow />)

    await typeAndSend('Hello?')

    expect(await screen.findByRole('alert')).toHaveTextContent('temporarily unavailable')
    expect(screen.getByText('Hello?')).toBeInTheDocument() // The server saved it
    expect(screen.getByLabelText('Type your message')).toHaveValue('')
  })

  it('removes the message and restores the draft when the server cannot be reached', async () => {
    api.sendMessage.mockRejectedValue(new ApiError(0, 'Unable to reach CapeFix right now.'))
    render(<ChatWindow />)

    await typeAndSend('Hello?')

    expect(await screen.findByRole('alert')).toHaveTextContent('Unable to reach CapeFix')
    expect(screen.getByLabelText('Type your message')).toHaveValue('Hello?')
    expect(screen.queryByText('Hello?', { selector: 'div' })).not.toBeInTheDocument()
  })

  it('offers a new conversation when the message limit is reached', async () => {
    api.sendMessage.mockRejectedValue(new ApiError(409, 'This conversation has reached its limit.'))
    render(<ChatWindow />)

    const user = await typeAndSend('One more question')
    await user.click(await screen.findByRole('button', { name: 'Start a new conversation' }))

    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(loadSession()).toBeNull()
  })
})
