// Geliştirmede /health ve /api, Vite proxy üzerinden FastAPI'ye yönlendirilir.
export async function checkHealth() {
  const response = await fetch('/health', {
    signal: AbortSignal.timeout(5000),
  })
  if (!response.ok) {
    throw new Error(`API isteği başarısız: ${response.status}`)
  }
  return response.json()
}

async function readApiResponse(response) {
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    if (response.status === 409) {
      throw new Error('Önceki analiz sürüyor veya sırada bekliyor. Worker terminalinin açık olduğunu kontrol edin.')
    }
    const detail = typeof data?.detail === 'string' ? data.detail : `HTTP ${response.status}`
    throw new Error(`API isteği başarısız: ${detail}`)
  }
  return data
}

export async function uploadVideo(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch('/api/videos', {
    method: 'POST',
    body: formData,
  })
  return readApiResponse(response)
}

export async function createZone(videoId, name, points) {
  const response = await fetch(`/api/videos/${videoId}/zones`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, points }),
  })
  return readApiResponse(response)
}

export async function startAnalysis(videoId) {
  const response = await fetch('/api/analyses', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ video_id: videoId }),
  })
  return readApiResponse(response)
}

export async function getAnalysis(analysisId) {
  const response = await fetch(`/api/analyses/${encodeURIComponent(analysisId)}`)
  return readApiResponse(response)
}
