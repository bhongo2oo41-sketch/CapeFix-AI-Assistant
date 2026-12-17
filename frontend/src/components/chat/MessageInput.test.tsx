import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import { MAX_MESSAGE_LENGTH, MessageInput } from './MessageInput'

function setup(onSend = vi.fn(() => Promise.resolve(true))) {
  const user = userEvent.setup()
  render(<MessageInput onSend={onSend} />)
  // Find elements the way a user would: by their accessible label or role.
  const textbox = screen.getByLabelText('Type your message')
  const sendButton = screen.getByRole('button', { name: 'Send' })
  return { user, onSend, textbox, sendButton }
}

describe('MessageInput', () => {
  it('disables Send until there is text', async () => {
    const { user, textbox, sendButton } = setup()
    expect(sendButton).toBeDisabled()

    await user.type(textbox, '   ')
    expect(sendButton).toBeDisabled()

    await user.type(textbox, 'Hello')
    expect(sendButton).toBeEnabled()
  })

  it('sends on Enter and clears the input', async () => {
    const { user, onSend, textbox } = setup()

    await user.type(textbox, 'Hello{Enter}')

    expect(onSend).toHaveBeenCalledWith('Hello')
    expect(textbox).toHaveValue('')
  })

  it('inserts a new line on Shift+Enter instead of sending', async () => {
    const { user, onSend, textbox } = setup()

    await user.type(textbox, 'Line 1{Shift>}{Enter}{/Shift}Line 2')

    expect(onSend).not.toHaveBeenCalled()
    expect(textbox).toHaveValue('Line 1\nLine 2')
  })

  it('restores the text if sending fails', async () => {
    const { user, textbox, sendButton } = setup(vi.fn(() => Promise.resolve(false)))

    await user.type(textbox, 'Please call me')
    await user.click(sendButton)

    expect(textbox).toHaveValue('Please call me')
  })

  it('limits message length to match the backend', () => {
    const { textbox } = setup()

    expect(textbox).toHaveAttribute('maxLength', String(MAX_MESSAGE_LENGTH))
  })
})
