import { afterEach, describe, expect, it, vi } from 'vitest'

import { ApiError, apiRequest } from './client'

/** Replace the global fetch with a fake that returns `response`. */
function mockFetch(response: Response | Error) {
  const fetchMock = vi.fn(() =>
    response instanceof Error ? Promise.reject(response) : Promise.resolve(response),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('apiRequest', () => {
  it('returns parsed JSON on success', async () => {
    mockFetch(jsonResponse({ hello: 'world' }))

    await expect(apiRequest<{ hello: string }>('/test')).resolves.toEqual({ hello: 'world' })
  })

  it('sends JSON body and conversation token headers', async () => {
    const fetchMock = mockFetch(jsonResponse({}, 201))

    await apiRequest('/conversations/abc/messages', {
      method: 'POST',
      body: { content: 'Hi' },
      token: 'secret-token',
    })

    expect(fetchMock).toHaveBeenCalledWith('/api/v1/conversations/abc/messages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Conversation-Token': 'secret-token' },
      body: JSON.stringify({ content: 'Hi' }),
    })
  })

  it('throws ApiError with the backend detail message on HTTP errors', async () => {
    mockFetch(jsonResponse({ detail: 'Conversation not found.' }, 404))

    await expect(apiRequest('/test')).rejects.toMatchObject({
      name: 'ApiError',
      status: 404,
      message: 'Conversation not found.',
    })
  })

  it('uses a generic message when the error body is not JSON', async () => {
    mockFetch(new Response('Bad gateway', { status: 502 }))

    await expect(apiRequest('/test')).rejects.toMatchObject({
      status: 502,
      message: 'Something went wrong. Please try again.',
    })
  })

  it('throws ApiError with status 0 when the server cannot be reached', async () => {
    mockFetch(new TypeError('Failed to fetch'))

    const error = await apiRequest('/test').catch((err: unknown) => err)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ status: 0 })
  })
})
