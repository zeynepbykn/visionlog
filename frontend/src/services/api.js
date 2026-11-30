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
