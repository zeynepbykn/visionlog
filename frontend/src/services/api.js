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

export function createZone(videoId, zone) {
  return apiRequest(`/api/videos/${encodeURIComponent(videoId)}/zones`, {
    method: 'POST',
    json: zone,
  })
}

export function startAnalysis(videoId, zoneId, passageConfig = null) {
  const body = { video_id: videoId, zone_id: zoneId }
  if (passageConfig !== null) body.passage_config = passageConfig
  return apiRequest('/api/analyses', {
    method: 'POST',
    json: body,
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
