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
