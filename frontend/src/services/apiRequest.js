export class ConnectionError extends Error {}

export async function apiRequest(url, { json, messages, ...options } = {}) {
  if (json !== undefined) {
    options.headers = { ...options.headers, 'Content-Type': 'application/json' }
    options.body = JSON.stringify(json)
  }

  let response
  let data
  try {
    response = await fetch(url, options)
    if (response.status === 204) return null
    data = await response.json()
  } catch (error) {
    if (error.name === 'TimeoutError') throw new ConnectionError('Sunucu zamanında yanıt vermedi.')
    if (error instanceof TypeError) throw new ConnectionError('Sunucuyla bağlantı kurulamadı.')
    if (!(error instanceof SyntaxError)) throw error
    if (response?.ok) throw new Error('Sunucudan geçersiz yanıt alındı.')
    // Hata yanıtı JSON değilse HTTP durumuna göre mesaj gösterilir.
  }

  if (!response.ok) {
    const detail = typeof data?.detail === 'string' ? data.detail : null
    const fallback = response.status === 422
      ? 'Gönderilen bilgileri kontrol edin.'
      : `İşlem tamamlanamadı (HTTP ${response.status}).`
    const error = new Error(messages?.[response.status] || detail || fallback)
    error.status = response.status
    throw error
  }
  return data
}
