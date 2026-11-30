<script setup>
import { computed, ref, watch } from 'vue'
import { getEventEvidenceUrl } from '../services/eventsApi'

const props = defineProps({
  event: {
    type: Object,
    default: null,
  },
  canReview: {
    type: Boolean,
    default: true,
  },
})

const emit = defineEmits(['review-event'])

const imageError = ref(false)
const decision = ref('')
const note = ref('')
const statusMessage = ref('')

const evidenceUrl = computed(() => {
  if (!props.event?.id) return ''
  return getEventEvidenceUrl(props.event.id)
})

function formatTime(seconds) {
  if (seconds === null || seconds === undefined) return 'Devam Ediyor'
  return `${Number(seconds).toFixed(1)} sn`
}

function submitDecision(nextDecision) {
  if (!props.event || !props.canReview) return
  decision.value = nextDecision
  statusMessage.value =
    nextDecision === 'confirmed'
      ? 'Olay "Doğrulandı" olarak işaretlendi.'
      : 'Olay "Yanlış Alarm" olarak işaretlendi.'

  emit('review-event', {
    eventId: props.event.id,
    decision: nextDecision,
    note: note.value.trim(),
  })
}

watch(
  () => props.event?.id,
  () => {
    imageError.value = false
    decision.value = ''
    note.value = ''
    statusMessage.value = ''
  },
)
</script>

<template>
  <section aria-labelledby="evidence-panel-title" class="evidence-panel">
    <h2 id="evidence-panel-title">Olay ve Kanıt İnceleme</h2>

    <p v-if="!event" role="status">İncelemek için listeden bir olay seçin.</p>

    <div v-else class="panel-grid">
      <div class="evidence-box">
        <p v-if="imageError" role="status" class="missing-evidence">
          Kanıt görüntüsü bulunamadı.
        </p>
        <img
          v-else
          :src="evidenceUrl"
          :alt="`Olay #${event.id} kanıt görüntüsü`"
          @error="imageError = true"
        />
        <p class="caption">
          Kanıt zamanı: {{ formatTime(event.evidence_timestamp_s) }}
        </p>
      </div>

      <div class="details-box">
        <dl class="meta-list">
          <dt>Olay No</dt>
          <dd>#{{ event.id }}</dd>

          <dt>Olay Türü</dt>
          <dd>{{ event.event_type }}</dd>

          <dt>Bölge</dt>
          <dd>#{{ event.zone_id ?? '-' }}</dd>

          <dt>Kişi (Track)</dt>
          <dd>{{ event.track_id ?? '-' }}</dd>

          <dt>Başlangıç</dt>
          <dd>{{ formatTime(event.started_at_s) }}</dd>

          <dt>Bitiş</dt>
          <dd>{{ formatTime(event.ended_at_s) }}</dd>
        </dl>

        <div class="review-section">
          <label for="review-note">İnceleme notu (isteğe bağlı)</label>
          <textarea
            id="review-note"
            v-model="note"
            rows="3"
            :disabled="!canReview"
            placeholder="Kısa değerlendirme notu..."
          />

          <div class="review-actions">
            <button
              type="button"
              :disabled="!canReview"
              @click="submitDecision('confirmed')"
            >
              Doğrulandı
            </button>
            <button
              type="button"
              :disabled="!canReview"
              @click="submitDecision('false_positive')"
            >
              Yanlış Alarm
            </button>
          </div>

          <p v-if="!canReview" role="status">
            Olay değerlendirme kaydı henüz sunucuya bağlı değil.
          </p>
          <p v-else-if="statusMessage" role="status">{{ statusMessage }}</p>
        </div>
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
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.25rem;
  align-items: start;
}
.evidence-box img {
  display: block;
  width: 100%;
  height: auto;
  border: 1px solid #d0d7de;
}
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
  gap: 0.5rem;
}
</style>
