<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { getOrganizationOverview } from '../services/api.js'
import { formatVideoClock, getEvidenceTime } from '../utils/eventTime.js'
import { ruleLabels } from '../utils/ruleLabels.js'

defineProps({
  activeAnalysis: { type: Object, default: null },
  activeReady: Boolean,
  activeError: { type: String, default: '' },
})

const emit = defineEmits(['refresh-active'])
const summary = ref(null)
const loading = ref(false)
const error = ref('')
const statuses = {
  queued: 'Sırada', running: 'Çalışıyor', completed: 'Tamamlandı',
  cancelled: 'Durduruldu', failed: 'Başarısız',
}
const dates = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })
let timer

async function loadOverview(refreshActive = false) {
  if (loading.value) return
  if (refreshActive) emit('refresh-active')
  loading.value = true
  error.value = ''
  try {
    summary.value = await getOrganizationOverview()
  } catch (cause) {
    error.value = cause.message
  } finally {
    loading.value = false
  }
}

function historyUrl(analysisId, eventId) {
  const query = new URLSearchParams({ analiz: String(analysisId) })
  if (eventId != null) query.set('olay', String(eventId))
  return `#gecmis?${query}`
}

onMounted(() => {
  void loadOverview()
  timer = setInterval(() => { if (!document.hidden) void loadOverview() }, 10000)
})
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <main class="wrap overview workspace">
    <header class="overview-header">
      <div>
        <h1>İşletme özeti</h1>
        <p v-if="summary">{{ summary.organization_name }}</p>
      </div>
      <div class="overview-actions">
        <button type="button" class="btn outline" :disabled="loading" @click="loadOverview(true)">Özeti yenile</button>
        <a class="btn" href="#panel">Video analizi</a>
      </div>
    </header>
    <p v-if="loading && !summary" role="status">İşletme özeti yükleniyor…</p>
    <p v-if="error" role="alert">{{ error }}</p>

    <section class="overview-active" aria-labelledby="overview-active-title">
      <h2 id="overview-active-title">Aktif analiz</h2>
      <p v-if="activeError" role="status">{{ activeError }}</p>
      <div v-if="activeAnalysis" class="overview-active-content">
        <div>
          <strong>{{ activeAnalysis.video_name }}</strong>
          <p>{{ ruleLabels[activeAnalysis.rule_type] }} ·
            {{ activeAnalysis.cancel_requested_at ? 'Durduruluyor…' : statuses[activeAnalysis.status] }}</p>
        </div>
        <a href="#panel">Analiz panelini aç →</a>
      </div>
      <p v-else-if="!activeError" role="status">{{ activeReady ? 'Aktif analiz yok.' : 'Aktif analiz kontrol ediliyor…' }}</p>
    </section>

    <div v-if="summary" class="overview-grid">
      <section class="overview-list" aria-labelledby="overview-pending-title">
        <header class="overview-list-heading">
          <div class="pending-heading-group">
            <h2 id="overview-pending-title">İnceleme bekleyen olaylar</h2>
            <span class="pending-count" aria-label="Toplam bekleyen olay">{{ summary.pending_count }}</span>
          </div>
          <a href="#inceleme">Kuyruğu aç →</a>
        </header>
        <p v-if="!summary.pending_events.length">İnceleme bekleyen olay yok.</p>
        <p v-if="summary.pending_count > summary.pending_events.length">
          En yeni {{ summary.pending_events.length }} olay gösteriliyor.
        </p>
        <ul v-if="summary.pending_events.length">
          <li v-for="event in summary.pending_events" :key="event.id">
            <div class="overview-row-copy">
              <strong>{{ ruleLabels[event.event_type] || event.event_type }}</strong>
              <span>{{ event.video_name }} · {{ event.zone_name || 'Bölge bilgisi yok' }}</span>
              <small v-if="getEvidenceTime(event) !== null">Kanıt zamanı {{ formatVideoClock(getEvidenceTime(event)) }}</small>
            </div>
            <a :href="historyUrl(event.analysis_id, event.id)" :aria-label="`${event.video_name}, olay ${event.id} kanıtını aç`">
              Kanıtı aç →
            </a>
          </li>
        </ul>
      </section>

      <section class="overview-list" aria-labelledby="overview-recent-title">
        <header class="overview-list-heading">
          <h2 id="overview-recent-title">Son analizler</h2>
          <a href="#gecmis">Tüm geçmiş →</a>
        </header>
        <p v-if="!summary.recent_analyses.length">Henüz sonuçlanmış bir analiz yok.</p>
        <ul v-else>
          <li v-for="analysis in summary.recent_analyses" :key="analysis.id">
            <div class="overview-row-copy">
              <strong>{{ analysis.video_name }}</strong>
              <span>{{ analysis.zone_name || 'Bölge bilgisi yok' }} · {{ ruleLabels[analysis.rule_type] }}</span>
              <small>{{ statuses[analysis.status] }} · {{ dates.format(new Date(analysis.created_at)) }}</small>
            </div>
            <a :href="historyUrl(analysis.id)" :aria-label="`${analysis.video_name}, analiz ${analysis.id} kaydını aç`">Analizi aç →</a>
          </li>
        </ul>
      </section>
    </div>
  </main>
</template>

<style scoped>
.overview-header,.overview-actions,.overview-active-content,.overview-list-heading { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px; }
.overview-header p,.overview-active-content p { margin:6px 0 0; }
.overview .overview-active { padding:20px 22px; border:1px solid var(--line); border-left:4px solid var(--accent); background:var(--tint); }
.overview-active h2 { margin-bottom:10px; }
.overview-active p { margin-bottom:0; }
.overview-active-content strong,.overview-row-copy { overflow-wrap:anywhere; }
.overview-grid { display:grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap:20px; }
.overview-list { border:1px solid var(--line); border-radius:6px; padding:16px 20px; }
.overview-list-heading { margin-bottom:12px; }
.overview-list h2,.overview-active h2 { font-size:1.25rem; }
.pending-heading-group { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
.pending-count { border-radius:16px; padding:3px 10px; background:var(--accent-light); color:var(--navy); font-weight:700; }
.overview-list ul { padding:0; list-style:none; margin:0; }
.overview-list li { min-width:0; border-top:1px solid var(--line); padding:12px 0; display:grid; grid-template-columns:minmax(0,1fr) auto; gap:8px 12px; align-items:center; }
.overview-row-copy { display:grid; gap:4px; }
.overview-row-copy span,.overview-row-copy small { color:var(--muted); }
.overview a:not(.btn) { color:var(--accent-dark); font-weight:700; }
.overview a:not(.btn):hover { text-decoration:underline; }
@media (max-width:800px) {
  .overview-grid { grid-template-columns:minmax(0,1fr); }
}
@media (max-width:480px) {
  .overview-list li { grid-template-columns:minmax(0,1fr); }
  .overview-actions .btn,.overview-actions button { font-size:.875rem; padding:8px 12px; }
}
</style>
