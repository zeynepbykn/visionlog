import { computed, ref } from 'vue'

export function useProgressivePlayback({ videoElement, drawing, message, onTime }) {
  const analysisFrames = ref([])
  const activeDetections = ref([])
  const waitingForAnalysis = ref(false)
  let progressive = false
  let analysisFinished = false
  let userPaused = false
  let programmaticPauses = 0

  function resetPlayback() {
    analysisFrames.value = []
    activeDetections.value = []
    progressive = false
    analysisFinished = false
    waitingForAnalysis.value = false
    userPaused = false
    programmaticPauses = 0
  }

  function startProgressivePlayback() {
    drawing.value = false
    analysisFrames.value = []
    activeDetections.value = []
    progressive = true
    analysisFinished = false
    userPaused = false
    waitingForAnalysis.value = true
    if (videoElement.value) {
      pauseVideo()
      videoElement.value.currentTime = 0
    }
    onTime(0)
    message.value = 'Analiz başladı. Video ilk işlenen kareleri bekliyor.'
  }

  function updateActiveDetections() {
    const frames = analysisFrames.value
    if (!videoElement.value || frames.length === 0) {
      activeDetections.value = []
      return
    }
    const time = videoElement.value.currentTime
    let low = 0
    let high = frames.length
    while (low < high) {
      const middle = Math.floor((low + high) / 2)
      if (frames[middle].timestamp_s < time) low = middle + 1
      else high = middle
    }
    const previous = frames[Math.max(0, low - 1)]
    const next = frames[Math.min(low, frames.length - 1)]
    const closest = Math.abs(previous.timestamp_s - time) <= Math.abs(next.timestamp_s - time) ? previous : next
    activeDetections.value = Math.abs(closest.timestamp_s - time) <= 0.15 ? closest.detections : []
  }

  function latestFrameTime() {
    return analysisFrames.value.at(-1)?.timestamp_s ?? -1
  }

  const processedUntil = computed(latestFrameTime)

  function seekToEvidence(time) {
    const video = videoElement.value
    if (!video || !Number.isFinite(video.duration) || !Number.isFinite(time)) return
    userPaused = true
    waitingForAnalysis.value = false
    drawing.value = false
    pauseVideo()
    video.currentTime = Math.max(0, Math.min(video.duration, time))
    onPlaybackProgress()
  }

  function pauseVideo() {
    const video = videoElement.value
    if (video && !video.paused) {
      programmaticPauses += 1
      video.pause()
    }
  }

  function pauseAtProcessedFrame() {
    const video = videoElement.value
    if (!video || !progressive || analysisFinished) return
    if (analysisFrames.value.length === 0) {
      waitingForAnalysis.value = true
      pauseVideo()
      if (video.currentTime > 0) video.currentTime = 0
      return
    }
    const limit = latestFrameTime()
    if (video.currentTime >= limit) {
      waitingForAnalysis.value = true
      pauseVideo()
      if (video.currentTime > limit + 0.05) video.currentTime = limit
      message.value = 'Video analiz edilen son karede bekliyor; yeni kareler gelince devam edecek.'
    }
  }

  function onPlaybackProgress() {
    updateActiveDetections()
    onTime(videoElement.value?.currentTime ?? 0)
    pauseAtProcessedFrame()
  }

  function onVideoPause() {
    if (programmaticPauses > 0) {
      programmaticPauses -= 1
    } else if (progressive) {
      userPaused = true
    }
  }

  function onVideoPlay() {
    if (!progressive) return
    userPaused = false
    waitingForAnalysis.value = false
    pauseAtProcessedFrame()
  }

  async function resumeWhenReady() {
    const video = videoElement.value
    if (!video || !progressive || !waitingForAnalysis.value || userPaused) return
    if (!analysisFinished && latestFrameTime() <= video.currentTime + 0.1) return
    waitingForAnalysis.value = false
    try {
      await video.play()
      message.value = analysisFinished
        ? 'Analiz tamamlandı. Video kalan kareleri oynatıyor.'
        : 'Video işlenen karelere göre oynuyor; kırmızı kutu çizilen bölgedeki kişiyi gösterir.'
    } catch {
      message.value = 'Video otomatik oynatılamadı. Oynatma düğmesine basın.'
    }
  }

  function appendAnalysisFrames(frames) {
    if (!progressive || !Array.isArray(frames) || frames.length === 0) return
    analysisFrames.value.push(...frames)
    updateActiveDetections()
    void resumeWhenReady()
  }

  function finishProgressivePlayback(status) {
    analysisFinished = true
    if (status === 'completed') void resumeWhenReady()
    else {
      waitingForAnalysis.value = false
      pauseVideo()
      message.value = status === 'cancelled'
      ? 'Analiz durduruldu. Kaydedilen olaylar geçmişte incelenebilir.'
      : 'Analiz tamamlanamadı; video durduruldu.'
    }
  }

  return {
    analysisFrames,
    activeDetections,
    processedUntil,
    seekToEvidence,
    resetPlayback,
    onPlaybackProgress,
    onVideoPause,
    onVideoPlay,
    startProgressivePlayback,
    appendAnalysisFrames,
    finishProgressivePlayback,
  }
}
