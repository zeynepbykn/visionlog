<script setup>
import { nextTick, onMounted, ref } from 'vue'
import EventList from './EventList.vue'
import EventEvidencePanel from './EventEvidencePanel.vue'
import { ruleLabels } from '../utils/ruleLabels.js'
import { getAnalysis, getVideoContentUrl, listAnalysisHistory } from '../services/api.js'
import { getEvidenceTime } from '../utils/eventTime.js'
import { formatPassageSummary } from '../utils/passageSummary.js'

const props = defineProps({
  canReview: Boolean, canPlayVideo: Boolean,
  initialAnalysisId: { type: Number, default: null },
  initialEventId: { type: Number, default: null },
})

const statusLabels = { queued: 'Sırada', running: 'Çalışıyor', completed: 'Tamamlandı', failed: 'Başarısız', cancelled: 'Durduruldu' }
const dateFormatter = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })
const entries = ref([])
const nextBeforeId = ref(null)
const loading = ref(false)
const error = ref('')
const selectedAnalysis = ref(null)
const selectedEvent = ref(null)
const requestedEvent = ref(props.initialEventId)
const eventNotice = ref('')
const refreshToken = ref(0)
const pageTitle = ref(null)
const detailTitle = ref(null)
const video = ref(null)
const duration = ref(0)
const playbackTime = ref(0)
const videoError = ref('')
const evidencePanel = ref(null)
let pendingSeek = null

function resetPlayer() {
  duration.value = 0
  playbackTime.value = 0
  videoError.value = ''
  pendingSeek = null
}

function seekVideo(time) {
  if (!props.canPlayVideo || time === null) return
  if (!video.value || !Number.isFinite(video.value.duration)) {
    pendingSeek = time
    return
  }
  video.value.pause()
  video.value.currentTime = Math.min(time, video.value.duration)
  playbackTime.value = video.value.currentTime
  pendingSeek = null
}

function readVideoMetadata() {
  duration.value = video.value?.duration ?? 0
  if (pendingSeek !== null) seekVideo(pendingSeek)
}

async function inspectEvent(event) {
  seekVideo(getEvidenceTime(event))
  eventNotice.value = ''
  requestedEvent.value = null
  selectedEvent.value = event
  await nextTick()
  evidencePanel.value?.reveal()
}

async function loadHistory(append = false) {
  if (loading.value) return
  loading.value = true
  error.value = ''
  try {
    const { items, next_before_id } = await listAnalysisHistory(append ? nextBeforeId.value : null)
    entries.value = append ? [...entries.value, ...items] : items
    nextBeforeId.value = next_before_id
  } catch (cause) {
    error.value = cause.message
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  if (props.initialAnalysisId === null) {
    await loadHistory()
    return
  }
  loading.value = true
  try {
    await openAnalysis(await getAnalysis(props.initialAnalysisId))
  } catch (cause) {
    error.value = cause.message
  } finally {
    loading.value = false
  }
})

async function openAnalysis(analysis) {
  resetPlayer()
  selectedEvent.value = null
  selectedAnalysis.value = analysis
  await nextTick()
  detailTitle.value?.focus()
}

async function backToHistory() {
  if (props.initialAnalysisId !== null) {
    window.location.hash = 'gecmis'
    return
  }
  resetPlayer()
  selectedAnalysis.value = null
  selectedEvent.value = null
  await nextTick()
  pageTitle.value?.focus()
}

function applyReview(event) {
  selectedEvent.value = event
  refreshToken.value++
}
</script>

<template>
  <main class="wrap workspace history">
    <template v-if="!selectedAnalysis">
      <header class="history-heading">
        <div>
          <h1 ref="pageTitle" tabindex="-1">Analiz geçmişi</h1>
          <p>İşletmenizde sona eren analizleri açıp olayları ve kanıt karelerini inceleyin.</p>
        </div>
        <button v-if="initialAnalysisId === null" type="button" class="btn outline" :disabled="loading" @click="loadHistory()">
          Listeyi yenile
        </button>
        <a v-else class="btn outline" href="#gecmis">Geçmiş listesini aç</a>
      </header>
      <p v-if="loading" role="status">Analizler yükleniyor…</p>
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-if="!loading && !error && entries.length === 0">Henüz sonuçlanmış bir analiz yok.</p>

      <ul v-if="entries.length" class="history-list" aria-label="Geçmiş analizler">
        <li v-for="analysis in entries" :key="analysis.id">
          <div class="history-name">
            <strong>{{ analysis.video_name }}</strong>
            <span>{{ analysis.zone_name || 'Bölge bilgisi yok' }} · {{ ruleLabels[analysis.rule_type] }}</span>
            <span v-if="analysis.passage_summary">Geçiş sayımı · {{ formatPassageSummary(analysis.passage_summary) }}</span>
          </div>
          <time :datetime="analysis.created_at">{{ dateFormatter.format(new Date(analysis.created_at)) }}</time>
          <span class="history-state" :data-status="analysis.status">{{ statusLabels[analysis.status] }}</span>
          <button type="button" :aria-label="`${analysis.video_name}, analiz ${analysis.id} olaylarını aç`"
            @click="openAnalysis(analysis)">Olayları aç</button>
        </li>
      </ul>
      <button v-if="nextBeforeId !== null" type="button" class="more" :disabled="loading"
        @click="loadHistory(true)">Daha eski analizler</button>
    </template>
    <template v-else>
      <button type="button" class="btn outline history-back" @click="backToHistory">← Analiz geçmişine dön</button>
      <h1 ref="detailTitle" tabindex="-1">{{ selectedAnalysis.video_name }}</h1>
      <p>{{ selectedAnalysis.zone_name || 'Bölge bilgisi yok' }} · {{ ruleLabels[selectedAnalysis.rule_type] }} ·
        {{ dateFormatter.format(new Date(selectedAnalysis.created_at)) }} ·
        {{ statusLabels[selectedAnalysis.status] }}</p>
      <p v-if="selectedAnalysis.passage_result || selectedAnalysis.passage_summary" class="passage-summary" role="status">
        Geçiş sayımı · {{ formatPassageSummary(selectedAnalysis.passage_result || selectedAnalysis.passage_summary) }}
      </p>
      <div v-if="canPlayVideo" class="history-player">
        <video v-if="!videoError" ref="video" :src="getVideoContentUrl(selectedAnalysis.video_id)"
          aria-label="Analiz videosu" controls playsinline preload="metadata"
          @loadedmetadata="readVideoMetadata"
          @timeupdate="playbackTime = $event.target.currentTime"
          @error="videoError = 'Video açılamadı. Olayları ve kanıt karelerini inceleyebilirsiniz.'; duration = 0" />
        <p v-else role="status">{{ videoError }}</p>
      </div>
      <p v-if="eventNotice" role="status">{{ eventNotice }}</p>
      <EventList
        :analysis-id="selectedAnalysis.id"
        :requested-event-id="requestedEvent"
        @missing-requested-event="eventNotice = 'Bağlantıdaki olay bu analizde bulunamadı.'; requestedEvent = null"
        :selected-event-id="selectedEvent?.id"
        :refresh-token="refreshToken"
        :visible-until-s="Infinity"
        :archive-status="['queued', 'running'].includes(selectedAnalysis.status) ? null : selectedAnalysis.status"
        :video-duration="canPlayVideo ? duration : 0"
        :playback-time="playbackTime"
        @select-event="selectedEvent = $event"
        @inspect-event="inspectEvent"
      />
      <EventEvidencePanel v-if="selectedEvent" ref="evidencePanel" :event="selectedEvent" :can-review="canReview"
        :archive-status="['queued', 'running'].includes(selectedAnalysis.status) ? null : selectedAnalysis.status" @review-event="applyReview" />
    </template>
  </main>
</template>

<style scoped>
.history-heading { display: flex; justify-content: space-between; align-items: start; gap: 16px; flex-wrap: wrap; }
.history-heading p { margin-block: 8px 0; }
.history h1 { overflow-wrap: anywhere; }
.history-list { list-style: none; padding: 0; margin: 26px 0 0; border-top: 1px solid var(--line); }
.history-list li {
  display: grid;
  grid-template-columns: minmax(0, 2fr) auto minmax(105px, auto) auto;
  align-items: center;
  gap: 16px;
  padding: 16px 4px;
  border-bottom: 1px solid var(--line);
}
.history-name { display: grid; gap: 4px; overflow-wrap: anywhere; }
.history-name span, .history time { color: var(--muted); font-size: .9rem; }
.history-state { font-weight: 700; font-size: .9rem; }
.history-state[data-status="failed"] { color: #a3223b; }
.passage-summary { margin: 8px 0 0; color: var(--navy); font-weight: 600; }
.more { margin-top: 16px; }
.history-back { margin-bottom: 20px; }
.history-player { max-width: 900px; margin: 18px auto; }
.history-player video { display: block; width: 100%; border-radius: 6px; background: var(--navy); }
.history > section:first-of-type { background: white; border: 1px solid var(--line); padding: clamp(12px, 2vw, 24px); }
@media (max-width: 680px) {
  .history-list li { grid-template-columns: minmax(0, 1fr) auto; gap: 10px; }
  .history-name { grid-column: 1 / -1; }
  .history-list li button { justify-self: start; }
}
</style>
