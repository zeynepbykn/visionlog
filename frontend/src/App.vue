<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ConnectionError } from './services/apiRequest.js'
import { getCurrentUser, logout } from './services/authApi.js'
import LoginScreen from './components/LoginScreen.vue'
import { getAnalysis, startAnalysis } from './services/api.js'
import VideoZoneSetup from './components/VideoZoneSetup.vue'
import EventList from './components/EventList.vue'
import EventEvidencePanel from './components/EventEvidencePanel.vue'
import { fetchAnalysisFrames } from './services/eventsApi.js'

const currentUser = ref(null)
const checkingSession = ref(true)
const logoutError = ref('')
const canEdit = computed(() => ['platform_admin', 'business_admin'].includes(currentUser.value?.role))
const canReview = computed(() => currentUser.value?.role === 'event_reviewer')
const requestedAnalysisId = ref(null)

function showEvents() {
  const id = requestedAnalysisId.value
  if (canEdit.value || !Number.isSafeInteger(id) || id < 1) return
  if (analysisId.value === id) {
    eventsRefreshToken.value += 1
    return
  }
  selectedEvent.value = null
  analysisId.value = id
}

onMounted(async () => {
  try { currentUser.value = await getCurrentUser() }
  catch { currentUser.value = null }
  finally { checkingSession.value = false }
})

async function signOut() {
  logoutError.value = ''
  try {
    await logout()
    resetForNewVideo()
    requestedAnalysisId.value = null
    currentUser.value = null
  } catch (error) { logoutError.value = error.message }
}
const uploadedVideoId = ref(null)
const savedZoneId = ref(null)
const analysisId = ref(null)
const analysisStatus = ref('')
const analysisError = ref('')
const starting = ref(false)
const selectedEvent = ref(null)
const eventsRefreshToken = ref(0)
const videoZoneSetup = ref(null)
const playbackTimeS = ref(0)
let lastFrameIndex = -1
let pollTimer = null
let polling = false
let retryAt = 0

const statusLabels = {
  queued: 'Sırada',
  running: 'Çalışıyor',
  completed: 'Tamamlandı',
  failed: 'Başarısız',
  cancelled: 'İptal edildi',
}

function stopPolling() {
  retryAt = 0
  if (pollTimer !== null) clearInterval(pollTimer)
  pollTimer = null
}

function resetForNewVideo() {
  stopPolling()
  uploadedVideoId.value = null
  savedZoneId.value = null
  analysisId.value = null
  analysisStatus.value = ''
  analysisError.value = ''
  selectedEvent.value = null
  playbackTimeS.value = 0
  lastFrameIndex = -1
}

function videoUploaded(video) {
  uploadedVideoId.value = video.id
  savedZoneId.value = null
}

function zoneSaved(zone) {
  savedZoneId.value = zone.id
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
  if (!canEdit.value || uploadedVideoId.value === null || savedZoneId.value === null || starting.value) return
  const currentVideoId = uploadedVideoId.value
  starting.value = true
  analysisError.value = ''
  selectedEvent.value = null
  try {
    const analysis = await startAnalysis(currentVideoId, savedZoneId.value)
    if (uploadedVideoId.value !== currentVideoId) return
    analysisId.value = analysis.id
    analysisStatus.value = analysis.status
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
  }
}

onBeforeUnmount(stopPolling)
</script>

<template>
  <main v-if="checkingSession"><p role="status">Oturum kontrol ediliyor…</p></main>
  <LoginScreen v-else-if="!currentUser" @authenticated="currentUser = $event" />
  <main v-else>
    <h1>VisionLog</h1>
    <p>{{ currentUser.name }} · {{ currentUser.email }} <button type="button" @click="signOut">Çıkış yap</button></p>
    <p v-if="logoutError" role="alert">{{ logoutError }}</p>
    <p v-if="canEdit">Video yükleyip bölge kaydettikten sonra yasak bölge analizini başlatabilirsiniz.</p>
    <VideoZoneSetup
      v-if="canEdit"
      ref="videoZoneSetup"
      @video-selected="resetForNewVideo"
      @video-uploaded="videoUploaded"
      @zone-updated="savedZoneId = null"
      @zone-saved="zoneSaved"
      @playback-time="playbackTimeS = $event"
    />

    <section v-if="canEdit" aria-labelledby="analysis-title">
      <h2 id="analysis-title">Analiz</h2>
      <button
        type="button"
        :disabled="uploadedVideoId === null || savedZoneId === null || starting || ['queued', 'running'].includes(analysisStatus)"
        @click="startSelectedAnalysis"
      >
        {{ starting ? 'Başlatılıyor…' : 'Analizi başlat' }}
      </button>
      <p v-if="analysisId !== null" role="status">
        Analiz #{{ analysisId }}: {{ statusLabels[analysisStatus] || analysisStatus }}
      </p>
      <p v-if="['queued', 'running'].includes(analysisStatus)">
        Video, işlenen karelere göre ilerler; analiz geride kalırsa yeni kareler gelene kadar bekler.
        Olaylar ilgili video anına gelindiğinde listelenir.
      </p>
      <p v-if="analysisError" role="alert">{{ analysisError }}</p>
    </section>

    <form v-else @submit.prevent="showEvents">
      <label for="analysis-number">Analiz numarası</label>
      <input id="analysis-number" v-model.number="requestedAnalysisId" type="number" min="1" step="1" required />
      <button type="submit">Olayları göster</button>
      <p>Yöneticinin analiz ekranında görünen numarayı girin.</p>
      <p v-if="analysisId !== null" role="status">Analiz #{{ analysisId }}</p>
    </form>

    <EventList
      :analysis-id="analysisId"
      :selected-event-id="selectedEvent?.id"
      :refresh-token="eventsRefreshToken"
      :visible-until-s="canEdit ? playbackTimeS : Infinity"
      @select-event="selectedEvent = $event"
    />
    <EventEvidencePanel :event="selectedEvent" :can-review="canReview" @review-event="selectedEvent = $event; eventsRefreshToken += 1" />
  </main>
</template>
