<script setup>
import { computed, ref, useId, watch } from 'vue'
import { ruleLabels } from '../utils/ruleLabels.js'
import { formatVideoClock } from '../utils/eventTime.js'
import { fetchVideoZones, getEventEvidenceUrl, saveEventReview } from '../services/eventsApi'

const props = defineProps({
  archiveStatus: { type: String, default: null },
  canReview: { type: Boolean, default: false },
  event: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['review-event'])
const titleId = useId()
const reviewNoteId = useId()

const panel = ref(null)
const imageError = ref(false)

function reveal() {
  panel.value?.scrollIntoView({ block: 'nearest' })
}

defineExpose({ reveal })
const decision = ref('')
const note = ref('')
const statusMessage = ref('')
const zone = ref(null)
const zoneError = ref('')
const savingReview = ref(false)

const evidenceUrl = computed(() => {
  if (!props.event?.id) return ''
  return getEventEvidenceUrl(props.event.id)
})

function formatTime(seconds) {
  if (seconds === null || seconds === undefined || !Number.isFinite(Number(seconds))) return '—'
  return formatVideoClock(Number(seconds))
}

async function submitDecision(nextDecision) {
  if (!props.event || savingReview.value || !props.canReview) return
  const eventId = props.event.id
  savingReview.value = true
  statusMessage.value = ''
  try {
    const updated = await saveEventReview(eventId, nextDecision, note.value.trim())
    if (props.event?.id !== eventId) return
    decision.value = updated.review_status
    note.value = updated.review_note || ''
    statusMessage.value = decision.value === 'confirmed'
      ? 'Değerlendirme kaydedildi: Doğrulandı.'
      : 'Değerlendirme kaydedildi: Yanlış Alarm.'
    emit('review-event', updated)
  } catch (error) {
    if (props.event?.id === eventId) statusMessage.value = error.message
  } finally {
    savingReview.value = false
  }
}

watch(
  () => props.event,
  (event, previous) => {
    decision.value = event?.review_status || ''
    // Liste yenilenirken kullanıcının henüz kaydetmediği notu koru.
    if (event?.id !== previous?.id || note.value === (previous?.review_note || '')) {
      note.value = event?.review_note || ''
    }
  },
  { immediate: true },
)

watch(
  () => props.event?.id,
  async () => {
    const event = props.event
    imageError.value = false
    statusMessage.value = ''
    zone.value = null
    zoneError.value = ''
    if (!event?.video_id || !event?.zone_id) return
    const eventId = event.id
    try {
      const zones = await fetchVideoZones(event.video_id)
      if (props.event?.id !== eventId) return
      zone.value = zones.find(item => item.id === event.zone_id) || null
      if (!zone.value) zoneError.value = 'Bu olayın bölgesi bulunamadı.'
    } catch (error) {
      if (props.event?.id === eventId) zoneError.value = error.message
    }
  },
  { immediate: true },
)
</script>

<template>
  <section ref="panel" :aria-labelledby="titleId" class="evidence-panel">
    <h2 :id="titleId">Olay ve Kanıt İnceleme</h2>

    <p v-if="!event" role="status">İncelemek için listeden bir olay seçin.</p>

    <div v-else class="panel-grid">
      <div class="evidence-box">
        <p v-if="imageError" role="status" class="missing-evidence">
          Kanıt görüntüsü bulunamadı.
        </p>
        <div v-else class="evidence-frame">
          <img
            :src="evidenceUrl"
            :alt="`Olay #${event.id} kanıt görüntüsü`"
            @error="imageError = true"
          />
          <svg v-if="zone?.points?.length >= 3 || event.metadata?.detections?.length" class="evidence-zone" viewBox="0 0 1 1" preserveAspectRatio="none" aria-hidden="true">
            <polygon
              v-if="zone?.points?.length >= 3"
              :points="zone.points.map(([x, y]) => `${x},${y}`).join(' ')"
              fill="rgba(255, 190, 0, 0.22)"
              stroke="#ff8a00"
              stroke-width="0.005"
            />
            <g v-for="(person, index) in event.metadata?.detections || []" :key="index">
              <rect
                :x="person.bbox_xyxy[0]"
                :y="person.bbox_xyxy[1]"
                :width="person.bbox_xyxy[2] - person.bbox_xyxy[0]"
                :height="person.bbox_xyxy[3] - person.bbox_xyxy[1]"
                fill="none"
                :stroke="person.in_zone ? '#dc2626' : '#16a34a'"
                stroke-width="0.004"
              />
              <text
                :x="person.bbox_xyxy[0]"
                :y="Math.max(0.025, person.bbox_xyxy[1] - 0.006)"
                :fill="person.in_zone ? '#dc2626' : '#16a34a'"
                font-size="0.024"
                font-weight="bold"
                stroke="white"
                stroke-width="0.003"
                paint-order="stroke"
              >ID {{ person.track_id ?? '?' }}</text>
            </g>
          </svg>
        </div>
        <p v-if="zone" class="caption">Turuncu çizgi: {{ zone.name }} bölgesi.</p>
        <p v-else-if="zoneError" class="caption" role="status">{{ zoneError }}</p>
        <p v-if="event.metadata?.detections?.length" class="caption">Kırmızı kutu: çizilen bölgede. Yeşil kutu: bu bölgenin dışında; başka açıdan güvenli olduğu anlamına gelmez.</p>
        <p v-else class="caption">Bu olayın kanıt karesi için kişi kutuları kaydedilmemiş.</p>
        <p class="caption">
          Kanıt zamanı: {{ formatTime(event.evidence_timestamp_s) }}
        </p>
      </div>

      <div class="details-box">
        <dl class="meta-list">
          <dt>Olay No</dt>
          <dd>#{{ event.id }}</dd>

          <dt>Olay Türü</dt>
          <dd>{{ ruleLabels[event.event_type] || event.event_type }}</dd>

          <dt>Bölge</dt>
          <dd>#{{ event.zone_id ?? '-' }}</dd>

          <template v-if="event.event_type === 'capacity_exceeded'">
            <dt>Kanıt karesindeki kişi sayısı</dt>
            <dd>{{ event.metadata?.person_count ?? '—' }}</dd>
            <dt>Kişi sınırı</dt>
            <dd>{{ event.metadata?.max_people ?? '—' }}</dd>
          </template>
          <template v-else>
            <dt>Kişi (Track)</dt>
            <dd>{{ event.track_id ?? '-' }}</dd>
          </template>

          <dt>Başlangıç</dt>
          <dd>{{ formatTime(event.started_at_s) }}</dd>

          <dt>Bitiş</dt>
          <dd>{{ !archiveStatus && event.ended_at_s == null ? 'Devam ediyor' : formatTime(event.ended_at_s) }}</dd>

          <dt>Değerlendirme</dt>
          <dd>{{ decision === 'confirmed' ? 'Doğrulandı' : decision === 'false_positive' ? 'Yanlış Alarm' : 'Henüz değerlendirilmedi' }}</dd>
        </dl>

        <div v-if="canReview" class="review-section">
          <p class="caption">Olayı inceleyen görevli, görüntüye göre gerçek bir kural ihlali varsa “Doğrulandı”, tespit hatalıysa “Yanlış Alarm” seçer.</p>
          <label :for="reviewNoteId">İnceleme notu (isteğe bağlı)</label>
          <textarea
            :id="reviewNoteId"
            v-model="note"
            rows="3"
            :disabled="savingReview"
            maxlength="1000"
            placeholder="Kısa değerlendirme notu..."
          />

          <div class="review-actions">
            <button
              type="button"
              :disabled="savingReview"
              @click="submitDecision('confirmed')"
            >
              Doğrulandı
            </button>
            <button
              type="button"
              :disabled="savingReview"
              @click="submitDecision('false_positive')"
            >
              Yanlış Alarm
            </button>
          </div>

          <p v-if="statusMessage" role="status">{{ statusMessage }}</p>
        </div>
        <p v-else-if="event.review_note">İnceleme notu: {{ event.review_note }}</p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.evidence-panel {
  margin-top: 1.5rem;
}
.panel-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr));
  gap: 1.25rem;
  align-items: start;
}
.evidence-box img {
  display: block;
  width: 100%;
  height: auto;
  border: 1px solid #d0d7de;
}
.evidence-frame { position: relative; }
.evidence-zone { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
.missing-evidence {
  padding: 1rem;
  border: 1px dashed #c93c37;
}
.caption {
  margin-top: 0.5rem;
  font-size: 0.9rem;
}
.meta-list {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 0.4rem 1rem;
  margin: 0 0 1rem;
}
.meta-list dt {
  font-weight: 600;
}
.meta-list dd {
  margin: 0;
}
.review-section {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.review-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
</style>
