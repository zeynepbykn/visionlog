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

function restrictedEntryUrl(videoId, zoneId) {
  return `/api/videos/${encodeURIComponent(videoId)}/zones/${encodeURIComponent(zoneId)}/restricted-entry`
}

export function getRestrictedEntrySettings(videoId, zoneId) {
  return apiRequest(restrictedEntryUrl(videoId, zoneId), { signal: AbortSignal.timeout(10000) })
}

export function updateRestrictedEntrySettings(videoId, zoneId, settings) {
  return apiRequest(restrictedEntryUrl(videoId, zoneId), {
    method: 'PUT',
    json: settings,
    signal: AbortSignal.timeout(10000),
  })
}

export function startAnalysis(videoId, zoneId) {
  return apiRequest('/api/analyses', {
    method: 'POST',
    json: { video_id: videoId, zone_id: zoneId },
    messages: { 409: 'Önceki analiz sürüyor veya sırada bekliyor. Tamamlandığında tekrar deneyin.' },
  })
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
