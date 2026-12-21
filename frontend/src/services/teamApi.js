import { apiRequest } from './apiRequest.js'

export function listEmployees() {
  return apiRequest('/api/team')
}

export function addEmployee(employee) {
  return apiRequest('/api/team', { method: 'POST', json: employee })
}

export function changeEmployeeRole(id, role) {
  return apiRequest(`/api/team/${id}/role`, { method: 'PUT', json: { role } })
}

export function deactivateEmployee(id) {
  return apiRequest(`/api/team/${id}/deactivate`, { method: 'PUT' })
}
