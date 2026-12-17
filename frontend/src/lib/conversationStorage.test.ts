import { describe, expect, it } from 'vitest'

import { clearSession, loadSession, saveSession } from './conversationStorage'

describe('conversationStorage', () => {
  it('saves and loads a session', () => {
    saveSession({ id: 'abc', token: 'secret' })

    expect(loadSession()).toEqual({ id: 'abc', token: 'secret' })
  })

  it('returns null when nothing is stored', () => {
    expect(loadSession()).toBeNull()
  })

  it('clears a session', () => {
    saveSession({ id: 'abc', token: 'secret' })
    clearSession()

    expect(loadSession()).toBeNull()
  })

  it.each([
    ['corrupt JSON', '{not json'],
    ['wrong shape', JSON.stringify({ id: 123 })],
    ['not an object', JSON.stringify('hello')],
  ])('ignores and removes invalid stored data (%s)', (_label, raw) => {
    localStorage.setItem('capefix.conversation', raw)

    expect(loadSession()).toBeNull()
    expect(localStorage.getItem('capefix.conversation')).toBeNull()
  })
})
