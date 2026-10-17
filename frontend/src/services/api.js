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
