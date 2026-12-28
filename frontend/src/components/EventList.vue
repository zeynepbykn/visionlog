<script setup>
import { computed, ref, useId, watch } from 'vue'
import EventTimeline from './EventTimeline.vue'
import { formatVideoClock, getEvidenceTime } from '../utils/eventTime.js'
import { fetchAnalysisEvents } from '../services/eventsApi'

const props = defineProps({
  analysisId: {
    type: [Number, String],
    default: null,
  },
  selectedEventId: {
    type: [Number, String],
    default: null,
  },
  refreshToken: {
    type: Number,
    default: 0,
  },
  requestedEventId: { type: Number, default: null },
  archiveStatus: { type: String, default: null },
  videoDuration: { type: Number, default: 0 },
  playbackTime: { type: Number, default: 0 },
  timelineUntil: { type: Number, default: Infinity },
  visibleUntilS: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['select-event', 'inspect-event', 'missing-requested-event'])
const titleId = useId()
const filterId = useId()
const openEventLabel = computed(() => {
  if (props.archiveStatus === 'cancelled') return 'Analiz durduruldu'
  if (props.archiveStatus) return 'İhlal sonu gözlenmedi'
  return 'Devam ediyor'
})

const events = ref([])
const loading = ref(false)
const errorMessage = ref('')
const selectedType = ref('all')

const EVENT_TYPE_LABELS = {
  restricted_entry: 'Yasak Bölgeye Giriş',
  no_helmet: 'Baretsiz Çalışma',
  capacity_exceeded: 'Kapasite Aşımı',
}

const availableTypes = computed(() => {
  const types = new Set(events.value.map((item) => item.event_type).filter(Boolean))
  return Array.from(types)
})

const filteredEvents = computed(() => {
  return events.value.filter((item) => {
    const eventTime = getEvidenceTime(item)
    return eventTime !== null
      && eventTime <= props.visibleUntilS + 0.05
      && (selectedType.value === 'all' || item.event_type === selectedType.value)
  })
})

const timelineEvents = computed(() => events.value.filter(item => {
  const time = getEvidenceTime(item)
  return time !== null && time <= props.timelineUntil && time <= props.videoDuration
}))

const selectedEvent = computed(() =>
  filteredEvents.value.find(item => item.id === props.selectedEventId) ?? null
)

watch(selectedEvent, (event) => {
  if (props.selectedEventId !== null) emit('select-event', event)
})

function formatEventType(type) {
  return EVENT_TYPE_LABELS[type] || type || '-'
}

function formatTime(seconds) {
  if (seconds === null || seconds === undefined || !Number.isFinite(Number(seconds))) return '—'
  return formatVideoClock(Number(seconds))
}

let requestSequence = 0

async function loadEvents(silent = false) {
  const request = ++requestSequence
  if (!props.analysisId) {
    events.value = []
    errorMessage.value = ''
    loading.value = false
    return
  }

  if (!silent) loading.value = true

  try {
    const data = await fetchAnalysisEvents(props.analysisId)
    if (request !== requestSequence) return
    events.value = Array.isArray(data) ? data : []
    errorMessage.value = ''
    if (props.requestedEventId !== null) {
      const requested = events.value.find(event => event.id === props.requestedEventId)
      if (requested) emit('inspect-event', requested)
      else emit('missing-requested-event')
    }
  } catch (error) {
    if (request !== requestSequence) return
    errorMessage.value = error instanceof Error ? error.message : 'Sunucuya erişilemedi.'
  } finally {
    if (request === requestSequence) loading.value = false
  }
}

watch(() => props.analysisId, () => {
  events.value = []
  selectedType.value = 'all'
  errorMessage.value = ''
  loadEvents()
}, { immediate: true })
watch(() => props.refreshToken, () => loadEvents(true))
</script>

<template>
  <section :aria-labelledby="titleId">
    <div class="header-row">
      <h2 :id="titleId">Tespit Edilen Olaylar</h2>
      <div class="controls">
        <label :for="filterId">Olay türü</label>
        <select :id="filterId" v-model="selectedType" :disabled="loading">
          <option value="all">Tümü</option>
          <option v-for="type in availableTypes" :key="type" :value="type">
            {{ formatEventType(type) }}
          </option>
        </select>
        <button type="button" :disabled="loading || !analysisId" @click="loadEvents()">
          Yenile
        </button>
      </div>
    </div>

    <EventTimeline v-if="videoDuration > 0 && Number.isFinite(videoDuration)"
      :key="analysisId"
      :events="timelineEvents"
      :duration="videoDuration"
      :current-time="playbackTime"
      :selected-event-id="selectedEventId"
      @inspect-event="emit('inspect-event', $event)"
    />
    <p v-if="!analysisId" role="status">Olayları görüntülemek için bir analiz seçin.</p>
    <p v-else-if="loading" role="status">Olaylar yükleniyor...</p>
    <div v-else-if="errorMessage" role="status" class="error-box">
      <p>{{ errorMessage }}</p>
      <button type="button" @click="loadEvents">Tekrar dene</button>
    </div>
    <p v-else-if="filteredEvents.length === 0" role="status">
      {{ archiveStatus ? 'Bu analizde gösterilecek olay bulunamadı.' : 'Bu video anına kadar gösterilecek olay bulunamadı.' }}
    </p>

    <div v-else class="event-scroll" role="region" aria-label="Olay tablosu" tabindex="0">
      <table class="event-table">
      <thead>
        <tr>
          <th scope="col">Olay Türü</th>
          <th scope="col">Bölge</th>
          <th scope="col">Kişi (Track)</th>
          <th scope="col">Başlangıç</th>
          <th scope="col">Bitiş</th>
          <th scope="col">Durum</th>
          <th scope="col">Değerlendirme</th>
          <th scope="col">İşlem</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="item in filteredEvents"
          :key="item.id"
          :class="{ selected: item.id === selectedEventId }"
        >
          <td>{{ formatEventType(item.event_type) }}</td>
          <td>#{{ item.zone_id ?? '-' }}</td>
          <td>{{ item.track_id ?? '-' }}</td>
          <td>{{ formatTime(item.started_at_s) }}</td>
          <td>{{ formatTime(item.ended_at_s) }}</td>
          <td>
            <span class="status-badge">
              {{ item.ended_at_s == null ? openEventLabel : 'Tamamlandı' }}
            </span>
          </td>
          <td>{{ item.review_status === 'confirmed' ? 'Doğrulandı' : item.review_status === 'false_positive' ? 'Yanlış Alarm' : 'Bekliyor' }}</td>
          <td>
            <button type="button" @click="emit('inspect-event', item)">
              İncele
            </button>
          </td>
        </tr>
      </tbody>
      </table>
    </div>
  </section>
</template>

<style scoped>
.header-row {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}
.controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}
.event-scroll { overflow-x: auto; }
.event-table {
  width: 100%;
  min-width: 650px;
  border-collapse: collapse;
}
.event-table th,
.event-table td {
  border: 1px solid #d0d7de;
  padding: 0.5rem 0.75rem;
  text-align: left;
}
.event-table tr.selected {
  background-color: #eef6ff;
}
.status-badge {
  font-weight: 600;
}
.error-box {
  padding: 0.75rem;
  border: 1px solid #c93c37;
}
</style>
