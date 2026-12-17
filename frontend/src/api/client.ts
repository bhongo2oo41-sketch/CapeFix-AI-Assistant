/**
 * A small wrapper around the browser's built-in `fetch`.
 *
 * Every API call goes through `apiRequest`, so headers, JSON handling and
 * error handling are written once. Components never call `fetch` directly.
 */

const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? '/api/v1'

/** Error thrown for any failed API call. `status` is 0 for network failures. */
export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

interface RequestOptions {
  method?: 'GET' | 'POST'
  body?: unknown
  token?: string
}

/**
 * Call the backend and return the parsed JSON response.
 *
 * `<T>` is a *generic*: the caller says what type the response has, e.g.
 * `apiRequest<MessageList>(...)` returns `Promise<MessageList>`.
 */
export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = {}
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  if (options.token) headers['X-Conversation-Token'] = options.token

  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method: options.method ?? 'GET',
      headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
    })
  } catch {
    // fetch only throws when no response arrives at all (offline, server down).
    throw new ApiError(0, 'Unable to reach CapeFix right now. Please check your connection.')
  }

  if (!response.ok) {
    throw new ApiError(response.status, await readErrorDetail(response))
  }
  return (await response.json()) as T
}

/** FastAPI errors look like {"detail": "..."}; fall back to a generic message. */
async function readErrorDetail(response: Response): Promise<string> {
  try {
    const data: unknown = await response.json()
    if (typeof data === 'object' && data !== null && 'detail' in data) {
      const { detail } = data as { detail: unknown }
      if (typeof detail === 'string') return detail
    }
  } catch {
    // Response body wasn't JSON; use the fallback below.
  }
  return 'Something went wrong. Please try again.'
}
