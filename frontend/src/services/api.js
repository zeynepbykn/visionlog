import { apiRequest } from './apiRequest.js'

// Geliştirmede /health ve /api, Vite proxy üzerinden FastAPI'ye yönlendirilir.
export function uploadVideo(file) {
  const formData = new FormData()
  formData.append('file', file)
  return apiRequest('/api/videos', { method: 'POST', body: formData })
}

export function listVideos() {
  return apiRequest('/api/videos', { signal: AbortSignal.timeout(10000) })
}

export function getVideoContentUrl(videoId) {
  return `/api/videos/${encodeURIComponent(videoId)}/content`
}

export function createZone(videoId, name, points) {
  return apiRequest(`/api/videos/${encodeURIComponent(videoId)}/zones`, {
    method: 'POST',
    json: { name, points },
  })
}

function zoneRuleUrl(videoId, zoneId, ruleType) {
  const rulePath = ruleType === 'capacity_exceeded' ? 'capacity' : 'restricted-entry'
  return `/api/videos/${encodeURIComponent(videoId)}/zones/${encodeURIComponent(zoneId)}/${rulePath}`
}

export function getZoneRuleSettings(videoId, zoneId, ruleType) {
  return apiRequest(zoneRuleUrl(videoId, zoneId, ruleType), { signal: AbortSignal.timeout(10000) })
}

export function updateZoneRuleSettings(videoId, zoneId, ruleType, settings) {
  return apiRequest(zoneRuleUrl(videoId, zoneId, ruleType), {
    method: 'PUT',
    json: settings,
    signal: AbortSignal.timeout(10000),
  })
}

export function startAnalysis(videoId, zoneId, ruleType = 'restricted_entry') {
  return apiRequest('/api/analyses', {
    method: 'POST',
    json: { video_id: videoId, zone_id: zoneId, rule_type: ruleType },
    messages: { 409: 'Önceki analiz sürüyor veya sırada bekliyor. Tamamlandığında tekrar deneyin.' },
  })
}

export function getOrganizationOverview() {
  return apiRequest('/api/overview', { signal: AbortSignal.timeout(10000) })
}

export function getActiveAnalysis() {
  return apiRequest('/api/analyses/active', { signal: AbortSignal.timeout(10000) })
}

export function cancelAnalysis(id) {
  return apiRequest(`/api/analyses/${encodeURIComponent(id)}/cancel`, {
    method: 'POST',
    signal: AbortSignal.timeout(10000),
  })
}

export function listAnalysisHistory(beforeId = null) {
  const query = beforeId === null ? '' : `?before_id=${encodeURIComponent(beforeId)}`
  return apiRequest(`/api/analyses${query}`, { signal: AbortSignal.timeout(10000) })
}

export function getAnalysis(analysisId) {
  return apiRequest(`/api/analyses/${encodeURIComponent(analysisId)}`, { signal: AbortSignal.timeout(10000) })
}
