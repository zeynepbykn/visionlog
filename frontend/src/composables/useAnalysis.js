import { computed, onBeforeUnmount, ref } from 'vue'
import { ConnectionError } from '../services/apiRequest.js'
import { getAnalysis, startAnalysis } from '../services/api.js'
import { fetchAnalysisFrames } from '../services/eventsApi.js'

export function useAnalysis(canEdit, clearSelection, activeAnalysis, refreshActive) {
  const uploadedVideoId = ref(null)
  const savedZoneId = ref(null)
  const analysisId = ref(null)
  const analysisStatus = ref('')
  const analysisError = ref('')
  const passageResult = ref(null)
  const starting = ref(false)
  const eventsRefreshToken = ref(0)
  const videoZoneSetup = ref(null)
  const playbackTimeS = ref(0)
  let lastFrameIndex = -1
  let pollTimer = null
  let polling = false
  let retryAt = 0

  const isActive = computed(() => ['queued', 'running'].includes(analysisStatus.value))
  const canStart = computed(() => canEdit.value && uploadedVideoId.value !== null
    && savedZoneId.value !== null && !starting.value && !isActive.value && !activeAnalysis.value
    && !videoZoneSetup.value?.passageBlocking)

  function stopPolling() {
    retryAt = 0
    if (pollTimer !== null) clearInterval(pollTimer)
    pollTimer = null
  }

  function resetForNewVideo() {
    resetAnalysisView()
    uploadedVideoId.value = null
    savedZoneId.value = null
  }

  function resetAnalysisView() {
    stopPolling()
    analysisId.value = null
    analysisStatus.value = ''
    analysisError.value = ''
    passageResult.value = null
    clearSelection()
    playbackTimeS.value = 0
    lastFrameIndex = -1
  }

  async function refreshAnalysis() {
    if (analysisId.value === null || polling || Date.now() < retryAt) return
    const currentAnalysisId = analysisId.value
    polling = true
    try {
      const analysis = await getAnalysis(currentAnalysisId)
      if (analysisId.value !== currentAnalysisId) return
      const frames = await fetchAnalysisFrames(currentAnalysisId, lastFrameIndex)
      if (analysisId.value !== currentAnalysisId) return
      analysisStatus.value = analysis.status
      analysisError.value = analysis.error_message || ''
      passageResult.value = analysis.passage_result ?? null
      if (frames.length) {
        lastFrameIndex = frames.at(-1).frame_index
        videoZoneSetup.value?.appendAnalysisFrames(frames)
      }
      // Olaylar sunucuda kayıtlı kalır; liste video zamanı gelince görünür.
      eventsRefreshToken.value += 1
      if (['completed', 'failed', 'cancelled'].includes(analysis.status)) {
        stopPolling()
        videoZoneSetup.value?.finishProgressivePlayback(analysis.status)
      }
    } catch (error) {
      if (analysisId.value !== currentAnalysisId) return
      if (error instanceof ConnectionError || [502, 503, 504].includes(error.status)) {
        retryAt = Date.now() + 3000
        analysisError.value = 'Analiz bilgileri alınamadı. Bağlantı yeniden deneniyor…'
        return
      }
      stopPolling()
      analysisError.value = error.message
      videoZoneSetup.value?.finishProgressivePlayback('failed')
    } finally {
      polling = false
    }
  }

  async function startSelectedAnalysis() {
    if (!canStart.value) return
    const currentVideoId = uploadedVideoId.value
    starting.value = true
    analysisError.value = ''
    clearSelection()
    try {
      const passageConfig = videoZoneSetup.value?.passageConfig ?? null
      const analysis = await startAnalysis(currentVideoId, savedZoneId.value, passageConfig)
      if (uploadedVideoId.value !== currentVideoId) return
      analysisId.value = analysis.id
      analysisStatus.value = analysis.status
      passageResult.value = analysis.passage_result ?? null
      playbackTimeS.value = 0
      lastFrameIndex = -1
      stopPolling()
      videoZoneSetup.value?.startProgressivePlayback()
      pollTimer = setInterval(refreshAnalysis, 1000)
      await refreshAnalysis()
    } catch (error) {
      if (uploadedVideoId.value !== currentVideoId) return
      analysisError.value = error.message
    } finally {
      starting.value = false
      void refreshActive()
    }
  }

  onBeforeUnmount(stopPolling)

  return {
    uploadedVideoId,
    savedZoneId,
    analysisId,
    analysisStatus,
    analysisError,
    passageResult,
    starting,
    isActive,
    canStart,
    eventsRefreshToken,
    videoZoneSetup,
    playbackTimeS,
    resetForNewVideo,
    resetAnalysisView,
    startSelectedAnalysis,
  }
}
