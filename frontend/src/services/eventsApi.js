// Geliştirmede /api istekleri Vite proxy üzerinden FastAPI'ye yönlendirilir.
export async function fetchAnalysisEvents(analysisId) {
  const response = await fetch(`/api/analyses/${encodeURIComponent(analysisId)}/events`, {
    signal: AbortSignal.timeout(5000),
  })

  if (response.status === 403) {
    throw new Error('Bu analizin olaylarını görüntüleme yetkiniz yok.')
  }
  if (response.status === 404) {
    throw new Error('İstenen analiz kaydı bulunamadı.')
  }
  if (!response.ok) {
    throw new Error(`Olay listesi alınamadı (HTTP ${response.status}).`)
  }

  return response.json()
}

// Sözleşme gereği fiziksel dosya yolu değil yetki kontrollü uç nokta kullanılır.
export function getEventEvidenceUrl(eventId) {
  return `/api/events/${encodeURIComponent(eventId)}/evidence`
}

export async function fetchVideoZones(videoId) {
  const response = await fetch(`/api/videos/${encodeURIComponent(videoId)}/zones`)
  if (!response.ok) throw new Error(`Bölge alınamadı (HTTP ${response.status}).`)
  return response.json()
}

export async function fetchAnalysisFrames(analysisId, afterFrameIndex = null) {
  const path = `/api/analyses/${encodeURIComponent(analysisId)}/frames`
  const url = afterFrameIndex === null ? path : `${path}?after_frame_index=${encodeURIComponent(afterFrameIndex)}`
  const response = await fetch(url)
  if (!response.ok) throw new Error(`Analizli video kareleri alınamadı (HTTP ${response.status}).`)
  return response.json()
}

export async function saveEventReview(eventId, decision, note) {
  const response = await fetch(`/api/events/${encodeURIComponent(eventId)}/review`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ decision, note }),
  })
  if (!response.ok) throw new Error(`Değerlendirme kaydedilemedi (HTTP ${response.status}).`)
  return response.json()
}
