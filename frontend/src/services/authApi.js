import { apiRequest } from './apiRequest.js'

export function login(email, password) {
  return apiRequest('/api/auth/login', { method: 'POST', json: { email, password } })
}

export function getCurrentUser() {
  return apiRequest('/api/auth/me')
}

export function logout() {
  return apiRequest('/api/auth/logout', { method: 'POST' })
}
