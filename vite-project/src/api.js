const BASE = import.meta.env.VITE_API_URL ?? ''
let accessToken = null
let refreshing = null

export const setAccessToken = (token) => { accessToken = token }

function readError(data) {
  if (!data) return 'Something went wrong. Please try again.'
  if (data.detail) return data.detail
  return Object.entries(data)
    .map(([field, messages]) => `${field.replace('_', ' ')}: ${[].concat(messages).join(' ')}`)
    .join(' ')
}

async function send(path, { method = 'GET', body } = {}) {
  const headers = {}
  if (body) headers['Content-Type'] = 'application/json'
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`
  return fetch(`${BASE}/api${path}`, {
    method,
    headers,
    credentials: 'include',
    body: body ? JSON.stringify(body) : undefined,
  })
}

async function parse(response) {
  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) throw Object.assign(new Error(readError(data)), { status: response.status })
  return data
}

// Refresh tokens work only once, so concurrent callers (including other tabs)
// must take turns.
export function refreshSession() {
  refreshing ??= (async () => {
    const run = async () => {
      const data = await parse(await send('/auth/refresh/', { method: 'POST' }))
      accessToken = data.access
      return data
    }
    return navigator.locks ? navigator.locks.request('auth-refresh', run) : run()
  })().finally(() => { refreshing = null })
  return refreshing
}

export async function api(path, options) {
  let response = await send(path, options)
  if (response.status === 401 && accessToken) {
    await refreshSession()
    response = await send(path, options)
  }
  return parse(response)
}