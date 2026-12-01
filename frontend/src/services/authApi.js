async function authRequest(path, options) {
  const response = await fetch(`/api/auth/${path}`, options)
  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new Error(data?.detail || `HTTP ${response.status}`)
  return data
}

export function login(email, password) {
  return authRequest('login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
}

export function getCurrentUser() {
  return authRequest('me')
}

export function logout() {
  return authRequest('logout', { method: 'POST' })
}
