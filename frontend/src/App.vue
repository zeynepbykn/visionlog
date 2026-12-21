<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useAnalysis } from './composables/useAnalysis.js'
import { getCurrentUser, logout } from './services/authApi.js'
import LandingPage from './components/LandingPage.vue'
import LoginScreen from './components/LoginScreen.vue'
import VideoZoneSetup from './components/VideoZoneSetup.vue'
import EventList from './components/EventList.vue'
import EventEvidencePanel from './components/EventEvidencePanel.vue'

const currentUser = ref(null)
const page = ref(window.location.hash)
const inWorkspace = computed(() => page.value === '#panel')

function navigate() {
  page.value = window.location.hash
  if (['', '#panel', '#giris', '#anasayfa'].includes(page.value)) window.scrollTo(0, 0)
}

function signedIn(user) {
  currentUser.value = user
  window.location.hash = 'panel'
}

onMounted(() => window.addEventListener('hashchange', navigate))
onBeforeUnmount(() => window.removeEventListener('hashchange', navigate))
const checkingSession = ref(true)
const logoutError = ref('')
const canEdit = computed(() => currentUser.value?.role === 'business_admin')
const canReview = computed(() => currentUser.value?.role === 'event_reviewer')
const requestedAnalysisId = ref(null)

const selectedEvent = ref(null)
const {
  uploadedVideoId, savedZoneId, analysisId, analysisStatus, analysisError,
  starting, isActive, canStart, eventsRefreshToken, videoZoneSetup, playbackTimeS,
  resetForNewVideo, startSelectedAnalysis,
} = useAnalysis(canEdit, () => { selectedEvent.value = null })

const stage = computed(() => {
  if (analysisId.value && analysisStatus.value === 'completed') return 3
  if (savedZoneId.value) return 2
  return uploadedVideoId.value ? 1 : 0
})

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
    window.location.hash = 'anasayfa'
  } catch (error) { logoutError.value = error.message }
}
</script>

<template>
  <main v-if="checkingSession"><p role="status">Oturum kontrol ediliyor…</p></main>
  <template v-else>
    <header class="site-header">
      <nav class="wrap" aria-label="Ana menü">
        <a href="#anasayfa"><img src="/visionlog.svg" width="152" alt="VisionLog" /></a>
        <a href="#ozellikler">Özellikler</a>
        <a href="#isleyis">Nasıl çalışır?</a>
        <a href="#araclar">Araçlar</a>
        <a href="#sorular">Sık sorulanlar</a>
        <div class="account">
          <template v-if="currentUser && inWorkspace">
            <span>{{ currentUser.name }}</span>
            <button @click="signOut">Çıkış yap</button>
          </template>
          <a v-else-if="currentUser" class="btn" href="#panel">Panele git</a>
          <a v-else-if="page !== '#giris'" class="btn" href="#giris">Giriş yap</a>
        </div>
      </nav>
    </header>
    <LoginScreen v-if="!currentUser && (inWorkspace || page === '#giris')" @authenticated="signedIn" />
    <LandingPage v-else-if="!inWorkspace" :logged-in="!!currentUser" />
    <main v-if="currentUser" v-show="inWorkspace" class="wrap workspace">
      <h1>{{ currentUser.role === 'platform_admin' ? 'Platform yönetimi' : canEdit ? 'Video analizi' : 'Olay inceleme' }}</h1>
      <p v-if="logoutError" role="alert">{{ logoutError }}</p>
      <ol v-if="canEdit" class="progress">
        <li v-for="(label, index) in ['Video yükle', 'Bölge çiz', 'Analiz et', 'Olayları incele']"
          :key="label" :aria-current="index === stage ? 'step' : undefined">{{ label }}</li>
      </ol>
      <VideoZoneSetup
        v-if="canEdit"
        ref="videoZoneSetup"
        @video-selected="resetForNewVideo"
        v-model:video-id="uploadedVideoId"
        v-model:zone-id="savedZoneId"
        @playback-time="playbackTimeS = $event"
      />

      <section v-if="canEdit" v-show="savedZoneId || analysisId" aria-labelledby="analysis-title">
        <h2 id="analysis-title">Analiz</h2>
        <div class="analysis-status">
          <button type="button" :disabled="!canStart" @click="startSelectedAnalysis">
            {{ starting ? 'Başlatılıyor…' : 'Analizi başlat' }}
          </button>
          <p v-if="analysisId !== null" role="status">
            Analiz #{{ analysisId }} · {{ statusLabels[analysisStatus] || analysisStatus }}
          </p>
        </div>
        <p v-if="isActive">
          Video, işlenen karelere göre ilerler; analiz geride kalırsa yeni kareler gelene kadar bekler.
          Olaylar ilgili video anına gelindiğinde listelenir.
        </p>
        <p v-if="analysisError" role="alert">{{ analysisError }}</p>
      </section>

      <p v-else-if="currentUser.role === 'platform_admin'">
        Video ve olay işlemleri için bir işletme hesabıyla giriş yapın.
      </p>
      <form v-else @submit.prevent="showEvents">
        <label for="analysis-number">Analiz numarası</label>
        <input id="analysis-number" v-model.number="requestedAnalysisId" type="number" min="1" step="1" required />
        <button type="submit">Olayları göster</button>
        <p>Yöneticinin analiz ekranında görünen numarayı girin.</p>
        <p v-if="analysisId !== null" role="status">Analiz #{{ analysisId }}</p>
      </form>

      <EventList
        v-if="analysisId"
        :analysis-id="analysisId"
        :selected-event-id="selectedEvent?.id"
        :refresh-token="eventsRefreshToken"
        :visible-until-s="canEdit ? playbackTimeS : Infinity"
        @select-event="selectedEvent = $event"
      />
      <EventEvidencePanel v-if="selectedEvent" :event="selectedEvent" :can-review="canReview" @review-event="selectedEvent = $event; eventsRefreshToken += 1" />
    </main>
  </template>
</template>
