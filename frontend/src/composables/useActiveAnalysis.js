import { onBeforeUnmount, ref, watch } from 'vue'
import { cancelAnalysis, getActiveAnalysis } from '../services/api.js'

export function useActiveAnalysis(canEdit) {
  const activeAnalysis = ref(null)
  const activeReady = ref(false)
  const activeError = ref('')
  const stopError = ref('')
  const stopNotice = ref('')
  const stopping = ref(false)
  let timer = null
  let request = 0
  let loading = false

  async function refreshActive() {
    if (!canEdit.value || loading || stopping.value) return
    const currentRequest = ++request
    loading = true
    try {
      const analysis = await getActiveAnalysis()
      if (request !== currentRequest) return
      activeReady.value = true
      activeAnalysis.value = analysis
      activeError.value = ''
      if (analysis && !analysis.cancel_requested_at) stopNotice.value = ''
    } catch (error) {
      if (request === currentRequest) activeError.value = 'Aktif analiz durumu alınamadı. Yeniden deneniyor…'
    } finally {
      if (request === currentRequest) loading = false
    }
  }

  async function stopActiveAnalysis() {
    const analysis = activeAnalysis.value
    if (!canEdit.value || !analysis || analysis.cancel_requested_at || stopping.value) return
    const currentRequest = ++request
    loading = false
    stopping.value = true
    stopError.value = ''
    stopNotice.value = ''
    try {
      const updated = await cancelAnalysis(analysis.id)
      if (request !== currentRequest) return
      activeAnalysis.value = updated.status === 'running' || updated.status === 'queued'
        ? { ...analysis, ...updated }
        : null
      if (updated.cancel_requested_at || updated.status === 'cancelled') {
        stopNotice.value = 'Durdurma isteği alındı. Kaydedilen olay ve kanıtlar analiz geçmişinde kalır.'
      }
    } catch (error) {
      if (request === currentRequest) stopError.value = error.message
    } finally {
      if (request === currentRequest) {
        stopping.value = false
        void refreshActive()
      }
    }
  }

  function reset() {
    if (timer !== null) clearInterval(timer)
    timer = null
    request++
    loading = false
    activeAnalysis.value = null
    activeReady.value = false
    activeError.value = ''
    stopError.value = ''
    stopNotice.value = ''
    stopping.value = false
  }

  watch(canEdit, (allowed) => {
    reset()
    if (!allowed) return
    void refreshActive()
    timer = setInterval(refreshActive, 2000)
  }, { immediate: true })
  onBeforeUnmount(reset)

  return { activeAnalysis, activeReady, activeError, stopError, stopNotice, stopping, refreshActive, stopActiveAnalysis }
}
