import { apiRequest } from './apiRequest.js'

// Geliştirmede /api istekleri Vite proxy üzerinden FastAPI'ye yönlendirilir.
export function fetchAnalysisEvents(analysisId) {
  return apiRequest(`/api/analyses/${encodeURIComponent(analysisId)}/events`, {
    signal: AbortSignal.timeout(5000),
    messages: {
      403: 'Bu analizin olaylarını görüntüleme yetkiniz yok.',
      404: 'İstenen analiz kaydı bulunamadı.',
    },
  })
}

// Sözleşme gereği fiziksel dosya yolu değil yetki kontrollü uç nokta kullanılır.
export function getEventEvidenceUrl(eventId) {
  return `/api/events/${encodeURIComponent(eventId)}/evidence`
}

export function fetchVideoZones(videoId) {
  return apiRequest(`/api/videos/${encodeURIComponent(videoId)}/zones`)
}

export function fetchAnalysisFrames(analysisId, afterFrameIndex = null) {
  const path = `/api/analyses/${encodeURIComponent(analysisId)}/frames`
  const url = afterFrameIndex === null ? path : `${path}?after_frame_index=${encodeURIComponent(afterFrameIndex)}`
  return apiRequest(url, { signal: AbortSignal.timeout(10000) })
}

export function fetchReviewQueue({ status = 'pending', beforeId = null, limit = 20 } = {}) {
  const query = new URLSearchParams({ status, limit: String(limit) })
  if (beforeId !== null) query.set('before_id', String(beforeId))
  return apiRequest(`/api/events?${query}`, {
    signal: AbortSignal.timeout(10000),
    messages: {
      403: 'İnceleme kuyruğunu görüntüleme yetkiniz yok.',
    },
  })
}

export function saveEventReview(eventId, decision, note) {
  return apiRequest(`/api/events/${encodeURIComponent(eventId)}/review`, {
    method: 'PUT',
    json: { decision, note },
  })
}

export function fetchEventImprovement(eventId) {
  return apiRequest(`/api/events/${encodeURIComponent(eventId)}/improvement`, {
    signal: AbortSignal.timeout(10000),
  })
}

export function saveEventImprovement(eventId, payload) {
  return apiRequest(`/api/events/${encodeURIComponent(eventId)}/improvement`, {
    method: 'PUT',
    json: payload,
    messages: {
      403: 'İyileştirme kaydı ekleme yetkiniz yok.',
    },
  })
}
