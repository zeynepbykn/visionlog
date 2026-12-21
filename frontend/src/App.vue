<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useActiveAnalysis } from './composables/useActiveAnalysis.js'
import { useAnalysis } from './composables/useAnalysis.js'
import { getCurrentUser, logout } from './services/authApi.js'
import LandingPage from './components/LandingPage.vue'
import OrganizationOverview from './components/OrganizationOverview.vue'
import AnalysisHistory from './components/AnalysisHistory.vue'
import TeamAccess from './components/TeamAccess.vue'
import LoginScreen from './components/LoginScreen.vue'
import ZoneRuleSettings from './components/ZoneRuleSettings.vue'
import { ruleLabels } from './utils/ruleLabels.js'
import { getEvidenceTime } from './utils/eventTime.js'
import VideoZoneSetup from './components/VideoZoneSetup.vue'
import EventList from './components/EventList.vue'
import EventEvidencePanel from './components/EventEvidencePanel.vue'

const currentUser = ref(null)
const page = ref(window.location.hash)
const route = computed(() => page.value.split('?')[0])
const inWorkspace = computed(() => route.value === '#panel')
const inTeam = computed(() => route.value === '#ekip')
const inHistory = computed(() => route.value === '#gecmis')
const inOverview = computed(() => route.value === '#ozet')
const inAccount = computed(() => inWorkspace.value || inTeam.value || inHistory.value || inOverview.value)
const historyQuery = computed(() => new URLSearchParams(page.value.split('?')[1] || ''))

function historyId(name) {
  const id = Number(historyQuery.value.get(name))
  return Number.isSafeInteger(id) && id > 0 ? id : null
}

function navigate() {
  page.value = window.location.hash
  if (['', '#panel', '#ekip', '#gecmis', '#ozet', '#giris', '#anasayfa'].includes(route.value)) window.scrollTo(0, 0)
}

function signedIn(user) {
  currentUser.value = user
  if (!inHistory.value) window.location.hash = accountHome.value
}

onMounted(() => window.addEventListener('hashchange', navigate))
onBeforeUnmount(() => window.removeEventListener('hashchange', navigate))
const checkingSession = ref(true)
const logoutError = ref('')
const canEdit = computed(() => currentUser.value?.role === 'business_admin')
const canReview = computed(() => currentUser.value?.role === 'event_reviewer')
const hasHistory = computed(() => !!currentUser.value?.organization_id && currentUser.value.role !== 'platform_admin')
const showHistory = computed(() => hasHistory.value && (inHistory.value || (inWorkspace.value && !canEdit.value)))
const accountHome = computed(() => {
  if (canEdit.value) return '#ozet'
  return hasHistory.value ? '#gecmis' : '#panel'
})

const selectedEvent = ref(null)
const evidencePanel = ref(null)
const {
  activeAnalysis, activeReady, activeError, stopError, stopNotice, stopping, refreshActive, stopActiveAnalysis,
} = useActiveAnalysis(canEdit)
const {
  uploadedVideoId, savedZoneId, analysisId, analysisStatus, analysisError,
  starting, isActive, canStart, eventsRefreshToken, videoZoneSetup, playbackTimeS,
  resetForNewVideo, resetAnalysisView, startSelectedAnalysis,
} = useAnalysis(canEdit, () => { selectedEvent.value = null }, activeAnalysis, refreshActive)

const rulesPanel = ref(null)
const ruleType = ref('restricted_entry')
const canStartWithRule = computed(() => canStart.value && !!rulesPanel.value?.ready)

function startWithSavedRule() {
  if (canStartWithRule.value) return startSelectedAnalysis(ruleType.value)
}

const stage = computed(() => {
  if (analysisId.value && analysisStatus.value === 'completed') return 3
  if (savedZoneId.value) return 2
  return uploadedVideoId.value ? 1 : 0
})

const archiveStatus = computed(() => ['completed', 'failed', 'cancelled'].includes(analysisStatus.value)
  ? analysisStatus.value : null)

async function inspectEvent(event) {
  const time = getEvidenceTime(event)
  if (time !== null) videoZoneSetup.value?.seekToEvidence(time)
  selectedEvent.value = event
  await nextTick()
  evidencePanel.value?.reveal()
}

const statusLabels = {
  queued: 'Sırada',
  running: 'Çalışıyor',
  completed: 'Tamamlandı',
  failed: 'Başarısız',
  cancelled: 'Durduruldu',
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
    currentUser.value = null
    window.location.hash = 'anasayfa'
  } catch (error) { logoutError.value = error.message }
}
</script>

<template>
  <main v-if="checkingSession"><p role="status">Oturum kontrol ediliyor…</p></main>
  <template v-else>
    <header class="site-header">
      <nav class="wrap" :class="{ 'account-nav': inAccount }" aria-label="Ana menü">
        <a href="#anasayfa"><img src="/visionlog.svg" width="152" alt="VisionLog" /></a>
        <a v-if="!inAccount" href="#ozellikler">Özellikler</a>
        <a v-if="!inAccount" href="#isleyis">Nasıl çalışır?</a>
        <a v-if="!inAccount" href="#araclar">Araçlar</a>
        <a v-if="!inAccount" href="#sorular">Sık sorulanlar</a>
        <div class="account">
          <template v-if="currentUser && inAccount">
            <a v-if="canEdit && !inOverview" class="btn outline" href="#ozet">İşletme özeti</a>
            <a v-if="canEdit && !inWorkspace && !inOverview" class="btn outline" href="#panel">Video analizi</a>
            <a v-if="hasHistory && !showHistory" class="btn outline" href="#gecmis">Analiz geçmişi</a>
            <a v-if="canEdit && !inTeam" class="btn outline" href="#ekip">Ekip ve Yetkiler</a>
            <span>{{ currentUser.name }}</span>
            <button @click="signOut">Çıkış yap</button>
          </template>
          <a v-else-if="currentUser" class="btn" :href="accountHome">Panele git</a>
          <a v-else-if="page !== '#giris'" class="btn" href="#giris">Giriş yap</a>
        </div>
      </nav>
    </header>
    <LoginScreen v-if="!currentUser && (inAccount || page === '#giris')" @authenticated="signedIn" />
    <LandingPage v-else-if="!inAccount" :logged-in="!!currentUser" :account-home="accountHome" />
    <OrganizationOverview v-if="canEdit && inOverview" :active-analysis="activeAnalysis"
      :active-ready="activeReady" :active-error="activeError" @refresh-active="refreshActive" />
    <main v-else-if="currentUser && inOverview" class="wrap workspace">
      <h1>İşletme özeti</h1>
      <p>Bu ekranı yalnızca işletme yöneticileri kullanabilir.</p>
      <a :href="accountHome">Panele dön</a>
    </main>
    <TeamAccess v-if="currentUser && inTeam && canEdit" />
    <main v-else-if="currentUser && inTeam" class="wrap workspace">
      <h1>Ekip ve Yetkiler</h1>
      <p>Bu ekranı yalnızca işletme yöneticileri kullanabilir.</p>
      <a href="#panel">Panele dön</a>
    </main>
    <AnalysisHistory v-if="showHistory" :key="page" :can-review="canReview" :can-play-video="canEdit"
      :initial-analysis-id="historyId('analiz')" :initial-event-id="historyId('olay')" />
    <main v-else-if="currentUser && inHistory" class="wrap workspace">
      <h1>Analiz geçmişi</h1>
      <p>Bu ekranı görüntülemek için bir işletme hesabıyla giriş yapın.</p>
      <a href="#panel">Panele dön</a>
    </main>
    <p v-if="(inTeam || inHistory || inOverview || showHistory) && logoutError" class="wrap" role="alert">{{ logoutError }}</p>
    <main v-if="currentUser && (canEdit || currentUser.role === 'platform_admin')" v-show="inWorkspace" class="wrap workspace">
      <h1>{{ currentUser.role === 'platform_admin' ? 'Platform yönetimi' : canEdit ? 'Video analizi' : 'Olay inceleme' }}</h1>
      <p v-if="logoutError" role="alert">{{ logoutError }}</p>
      <div v-if="canEdit && (activeAnalysis || activeError || stopError || stopNotice)"
        class="active-job" role="region" aria-labelledby="active-job-title">
        <div class="active-job-heading">
          <div>
            <h2 id="active-job-title">Aktif analiz</h2>
            <template v-if="activeAnalysis">
              <p class="active-job-video">{{ activeAnalysis.video_name }}</p>
              <p>{{ ruleLabels[activeAnalysis.rule_type] }}</p>
              <p role="status">
                Analiz #{{ activeAnalysis.id }} ·
                {{ activeAnalysis.cancel_requested_at ? 'Durduruluyor…' : statusLabels[activeAnalysis.status] }}
              </p>
            </template>
          </div>
          <button v-if="activeAnalysis" type="button" class="btn outline"
            :disabled="stopping || !!activeAnalysis.cancel_requested_at" @click="stopActiveAnalysis">
            {{ stopping || activeAnalysis.cancel_requested_at ? 'Durduruluyor…' : 'Analizi durdur' }}
          </button>
        </div>
        <p v-if="activeError" role="status">{{ activeError }}</p>
        <p v-if="stopError" role="alert">{{ stopError }}</p>
        <p v-if="stopNotice" role="status">{{ stopNotice }}</p>
        <a v-if="stopNotice && !activeAnalysis" href="#gecmis">Analiz geçmişini aç →</a>
      </div>
      <ol v-if="canEdit" class="progress">
        <li v-for="(label, index) in ['Video yükle', 'Bölge çiz', 'Analiz et', 'Olayları incele']"
          :key="label" :aria-current="index === stage ? 'step' : undefined">{{ label }}</li>
      </ol>
      <VideoZoneSetup
        v-if="canEdit"
        ref="videoZoneSetup"
        :analysis-locked="isActive || starting"
        @video-selected="resetForNewVideo"
        @zone-changed="resetAnalysisView"
        v-model:video-id="uploadedVideoId"
        v-model:zone-id="savedZoneId"
        @playback-time="playbackTimeS = $event"
      />

      <section v-if="canEdit" v-show="savedZoneId || analysisId" aria-labelledby="analysis-title">
        <h2 id="analysis-title">Analiz</h2>
        <div v-if="uploadedVideoId !== null && savedZoneId !== null" class="rule-selector">
          <label for="analysis-rule-type">Analiz kuralı</label>
          <select id="analysis-rule-type" v-model="ruleType" :disabled="starting">
            <option v-for="(label, type) in ruleLabels" :key="type" :value="type">{{ label }}</option>
          </select>
        </div>
        <ZoneRuleSettings
          v-if="uploadedVideoId !== null && savedZoneId !== null"
          :key="uploadedVideoId + ':' + savedZoneId + ':' + ruleType"
          ref="rulesPanel"
          :rule-type="ruleType"
          :video-id="uploadedVideoId"
          :zone-id="savedZoneId"
          :disabled="starting"
        />
        <div class="analysis-status">
          <button type="button" :disabled="!canStartWithRule" @click="startWithSavedRule">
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

      <EventList
        v-if="analysisId"
        :analysis-id="analysisId"
        :selected-event-id="selectedEvent?.id"
        :refresh-token="eventsRefreshToken"
        :visible-until-s="archiveStatus ? Infinity : playbackTimeS"
        :archive-status="archiveStatus"
        :video-duration="videoZoneSetup?.duration ?? 0"
        :playback-time="playbackTimeS"
        :timeline-until="archiveStatus ? Infinity : (videoZoneSetup?.processedUntil ?? -1)"
        @select-event="selectedEvent = $event"
        @inspect-event="inspectEvent"
      />
      <EventEvidencePanel v-if="selectedEvent" ref="evidencePanel" :event="selectedEvent" :can-review="canReview"
        :archive-status="archiveStatus" @review-event="selectedEvent = $event; eventsRefreshToken += 1" />
    </main>
  </template>
</template>
