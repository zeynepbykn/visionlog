<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAnalysis } from './composables/useAnalysis.js'
import { getCurrentUser, logout } from './services/authApi.js'
import LoginScreen from './components/LoginScreen.vue'
import VideoZoneSetup from './components/VideoZoneSetup.vue'
import EventList from './components/EventList.vue'
import EventEvidencePanel from './components/EventEvidencePanel.vue'

const currentUser = ref(null)
const checkingSession = ref(true)
const logoutError = ref('')
const canEdit = computed(() => ['platform_admin', 'business_admin'].includes(currentUser.value?.role))
const canReview = computed(() => currentUser.value?.role === 'event_reviewer')
const requestedAnalysisId = ref(null)

const selectedEvent = ref(null)
const {
  uploadedVideoId, savedZoneId, analysisId, analysisStatus, analysisError,
  starting, isActive, canStart, eventsRefreshToken, videoZoneSetup, playbackTimeS,
  resetForNewVideo, startSelectedAnalysis,
} = useAnalysis(canEdit, () => { selectedEvent.value = null })

const statusLabels = {
  queued: 'Sırada',
  running: 'Çalışıyor',
  completed: 'Tamamlandı',
  failed: 'Başarısız',
  cancelled: 'İptal edildi',
}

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
      v-model:video-id="uploadedVideoId"
      v-model:zone-id="savedZoneId"
      @playback-time="playbackTimeS = $event"
    />

    <section v-if="canEdit" aria-labelledby="analysis-title">
      <h2 id="analysis-title">Analiz</h2>
      <button
        type="button"
        :disabled="!canStart"
        @click="startSelectedAnalysis"
      >
        {{ starting ? 'Başlatılıyor…' : 'Analizi başlat' }}
      </button>
      <p v-if="analysisId !== null" role="status">
        Analiz #{{ analysisId }}: {{ statusLabels[analysisStatus] || analysisStatus }}
      </p>
      <p v-if="isActive">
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
