<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import EventEvidencePanel from './EventEvidencePanel.vue'
import { fetchReviewQueue } from '../services/eventsApi.js'
import { formatVideoClock, getEvidenceTime } from '../utils/eventTime.js'
import { ruleLabels } from '../utils/ruleLabels.js'

defineProps({
  canReview: { type: Boolean, default: false },
})

const filters = [
  { key: 'pending', label: 'Bekleyen' },
  { key: 'confirmed', label: 'Doğrulandı' },
  { key: 'false_positive', label: 'Yanlış Alarm' },
  { key: 'all', label: 'Tümü' },
]

const reviewStatusLabels = {
  pending: 'İnceleme bekliyor',
  confirmed: 'Doğrulandı',
  false_positive: 'Yanlış Alarm',
}

const dateFormatter = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })

const activeFilter = ref('pending')
const items = ref([])
const pendingCount = ref(0)
const nextBeforeId = ref(null)
const selectedEvent = ref(null)
const loading = ref(false)
const error = ref('')
const notice = ref('')
const evidencePanel = ref(null)

const selectedArchiveStatus = computed(() => {
  const status = selectedEvent.value?.analysis_status
  return ['completed', 'failed', 'cancelled'].includes(status) ? status : null
})

function reviewStateKey(event) {
  return event?.review_status || 'pending'
}

function historyEventUrl(event) {
  const query = new URLSearchParams({ analiz: String(event.analysis_id), olay: String(event.id) })
  return `#gecmis?${query}`
}

async function loadQueue({ append = false, preserveSelection = true } = {}) {
  if (loading.value) return
  loading.value = true
  error.value = ''
  if (!append) notice.value = ''
  try {
    const data = await fetchReviewQueue({
      status: activeFilter.value,
      beforeId: append ? nextBeforeId.value : null,
    })
    items.value = append ? [...items.value, ...data.items] : data.items
    pendingCount.value = data.pending_count
    nextBeforeId.value = data.next_before_id

    if (preserveSelection && selectedEvent.value) {
      const match = items.value.find(item => item.id === selectedEvent.value.id)
      selectedEvent.value = match || items.value[0] || null
    } else if (!append) {
      selectedEvent.value = items.value[0] || null
    }
  } catch (cause) {
    error.value = cause.message
  } finally {
    loading.value = false
  }
}

async function changeFilter(nextFilter) {
  if (activeFilter.value === nextFilter && !error.value) return
  activeFilter.value = nextFilter
  selectedEvent.value = null
  nextBeforeId.value = null
  await loadQueue({ append: false, preserveSelection: false })
}

async function selectItem(event) {
  selectedEvent.value = event
  notice.value = ''
  if (window.innerWidth <= 960) {
    await nextTick()
    evidencePanel.value?.reveal()
  }
}

function applyReview(updated) {
  const index = items.value.findIndex(item => item.id === updated.id)
  if (index === -1) return

  const previous = items.value[index]
  const wasPending = !previous.review_status
  const merged = { ...previous, ...updated }

  if (wasPending && merged.review_status) {
    pendingCount.value = Math.max(0, pendingCount.value - 1)
  }

  const label = merged.review_status === 'confirmed' ? 'Doğrulandı' : 'Yanlış Alarm'

  if (activeFilter.value === 'pending' || (activeFilter.value !== 'all' && activeFilter.value !== merged.review_status)) {
    const nextItems = items.value.filter(item => item.id !== updated.id)
    items.value = nextItems
    selectedEvent.value = nextItems[index] || nextItems[index - 1] || null
    notice.value = `Olay #${updated.id} "${label}" olarak kaydedildi.`
  } else {
    items.value = items.value.map(item => (item.id === updated.id ? merged : item))
    selectedEvent.value = merged
    notice.value = `Olay #${updated.id} güncellendi: ${label}.`
  }
}

onMounted(() => {
  void loadQueue({ append: false, preserveSelection: false })
})
</script>

<template>
  <main class="wrap workspace queue-page">
    <header class="queue-header">
      <div>
        <h1>İnceleme kuyruğu</h1>
        <p>
          {{
            canReview
              ? 'Analizleri tek tek açmadan bekleyen olayları inceleyip doğrudan karar verin.'
              : 'İşletmenizdeki olayları ve inceleme durumlarını salt okunur olarak görüntüleyin.'
          }}
        </p>
      </div>
      <div class="queue-actions">
        <button type="button" class="btn outline" :disabled="loading" @click="loadQueue({ append: false })">
          {{ loading ? 'Yenileniyor…' : 'Listeyi yenile' }}
        </button>
      </div>
    </header>

    <div class="queue-filters" role="group" aria-label="Olay durumu filtresi">
      <button
        v-for="filter in filters"
        :key="filter.key"
        type="button"
        class="filter-btn"
        :class="{ active: activeFilter === filter.key }"
        :aria-pressed="activeFilter === filter.key"
        @click="changeFilter(filter.key)"
      >
        <span>{{ filter.label }}</span>
        <span v-if="filter.key === 'pending'" class="count-pill">{{ pendingCount }}</span>
      </button>
    </div>

    <p v-if="notice" class="queue-notice" role="status">{{ notice }}</p>

    <div v-if="error" class="queue-error" role="alert">
      <p>{{ error }}</p>
      <button type="button" class="btn outline" :disabled="loading" @click="loadQueue({ append: false })">
        Tekrar dene
      </button>
    </div>

    <p v-if="loading && !items.length" role="status">Olaylar yükleniyor…</p>

    <p v-else-if="!loading && !error && !items.length" class="queue-empty" role="status">
      {{
        activeFilter === 'pending'
          ? 'İnceleme bekleyen olay bulunmamaktadır.'
          : 'Bu filtrede gösterilecek olay bulunmamaktadır.'
      }}
    </p>

    <div v-else-if="items.length" class="queue-layout">
      <section class="queue-column" aria-label="Olay kuyruğu">
        <ul class="queue-cards">
          <li v-for="event in items" :key="event.id" class="queue-card-item">
            <button
              type="button"
              class="queue-card"
              :class="{ selected: selectedEvent?.id === event.id }"
              :aria-current="selectedEvent?.id === event.id ? 'true' : undefined"
              @click="selectItem(event)"
            >
              <div class="card-top">
                <strong class="card-type">{{ ruleLabels[event.event_type] || event.event_type }}</strong>
                <span class="status-badge" :data-state="reviewStateKey(event)">
                  {{ reviewStatusLabels[reviewStateKey(event)] }}
                </span>
              </div>
              <p class="card-source">
                {{ event.video_name }} · {{ event.zone_name || 'Bölge bilgisi yok' }}
              </p>
              <div class="card-meta">
                <span>Olay #{{ event.id }}</span>
                <span v-if="getEvidenceTime(event) !== null">
                  Kanıt {{ formatVideoClock(getEvidenceTime(event)) }}
                </span>
                <time :datetime="event.created_at">{{ dateFormatter.format(new Date(event.created_at)) }}</time>
              </div>
            </button>
          </li>
        </ul>

        <button
          v-if="nextBeforeId !== null"
          type="button"
          class="btn outline more-btn"
          :disabled="loading"
          @click="loadQueue({ append: true })"
        >
          {{ loading ? 'Yükleniyor…' : 'Daha eski olaylar' }}
        </button>
      </section>

      <div class="queue-detail">
        <div v-if="selectedEvent" class="detail-context">
          <span>
            <strong>{{ selectedEvent.video_name }}</strong>
            · {{ selectedEvent.zone_name || 'Bölge bilgisi yok' }}
          </span>
          <a :href="historyEventUrl(selectedEvent)">Analiz kaydında aç →</a>
        </div>
        <EventEvidencePanel
          ref="evidencePanel"
          :event="selectedEvent"
          :can-review="canReview"
          :archive-status="selectedArchiveStatus"
          @review-event="applyReview"
        />
      </div>
    </div>
  </main>
</template>

<style scoped>
.queue-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  gap: 16px;
  flex-wrap: wrap;
}
.queue-header p { margin: 6px 0 0; }
.queue-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 20px;
}
.queue-page .filter-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: white;
  color: var(--navy);
  border: 1px solid var(--line);
  padding: 8px 14px;
  font-size: 0.92rem;
}
.queue-page .filter-btn:hover:not(:disabled) {
  background: var(--tint);
  color: var(--accent);
  border-color: var(--accent);
  opacity: 1;
}
.queue-page .filter-btn.active {
  background: var(--navy);
  color: white;
  border-color: var(--navy);
}
.count-pill {
  border-radius: 999px;
  padding: 2px 8px;
  font-size: 0.82rem;
  background: var(--accent-light);
  color: var(--navy);
  font-weight: 700;
}
.filter-btn.active .count-pill {
  background: white;
  color: var(--navy);
}
.queue-notice {
  margin-top: 14px;
  padding: 10px 14px;
  border-radius: 6px;
  background: #edf7f1;
  border: 1px solid #b7dfca;
  color: #1c6445;
  font-weight: 600;
}
.queue-error {
  margin-top: 14px;
  padding: 12px 16px;
  border-radius: 6px;
  background: #fdf2f2;
  border: 1px solid #f2c4c4;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.queue-error p { margin: 0; color: #9c2b2b; }
.queue-empty { margin-top: 20px; }
.queue-layout {
  display: grid;
  grid-template-columns: minmax(300px, 380px) minmax(0, 1fr);
  gap: 20px;
  align-items: start;
  margin-top: 20px;
}
.queue-cards {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  gap: 10px;
}
.queue-card-item { min-width: 0; }
.queue-page .queue-card {
  width: 100%;
  text-align: left;
  display: grid;
  gap: 6px;
  padding: 14px 16px;
  background: white;
  color: var(--navy);
  border: 1px solid var(--line);
  border-left: 4px solid var(--line);
  border-radius: 6px;
  font-family: inherit;
  font-weight: 400;
}
.queue-page .queue-card:hover:not(:disabled) {
  background: var(--tint);
  color: var(--navy);
  border-color: var(--accent);
  opacity: 1;
}
.queue-page .queue-card.selected {
  background: var(--tint);
  border-color: var(--accent);
  border-left-color: var(--accent);
}
.queue-page .queue-card:focus-visible,
.queue-page .filter-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.card-type {
  font-family: var(--display);
  font-size: 1rem;
  color: var(--navy);
}
.status-badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
}
.status-badge[data-state="pending"] {
  background: #fef5e5;
  color: #8f5c00;
  border: 1px solid #f0d090;
}
.status-badge[data-state="confirmed"] {
  background: #e9f6ef;
  color: #1f6d4c;
  border: 1px solid #b6dfc8;
}
.status-badge[data-state="false_positive"] {
  background: #fdeeee;
  color: #a82c2c;
  border: 1px solid #efc0c0;
}
.card-source {
  margin: 0;
  font-size: 0.9rem;
  color: var(--muted);
  overflow-wrap: anywhere;
}
.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 12px;
  font-size: 0.82rem;
  color: var(--muted);
}
.more-btn {
  width: 100%;
  margin-top: 12px;
}
.queue-detail {
  min-width: 0;
  display: grid;
  gap: 12px;
}
.detail-context {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding: 10px 14px;
  border: 1px solid var(--line);
  border-radius: 6px;
  background: var(--tint);
  font-size: 0.92rem;
}
.detail-context span { overflow-wrap: anywhere; }
.detail-context a {
  color: var(--accent);
  font-weight: 700;
  white-space: nowrap;
}
@media (max-width: 960px) {
  .queue-layout {
    grid-template-columns: minmax(0, 1fr);
  }
}
@media (max-width: 480px) {
  .queue-page .queue-card {
    padding: 12px 14px;
  }
  .queue-filters {
    gap: 6px;
  }
  .queue-page .filter-btn {
    padding: 7px 10px;
    font-size: 0.86rem;
  }
}
</style>
