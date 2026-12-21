<script setup>
import { ref, watch } from 'vue'
import { listVideos } from '../services/api.js'
import { fetchVideoZones } from '../services/eventsApi.js'

const props = defineProps({
  videoId: { type: Number, default: null },
  zoneId: { type: Number, default: null },
  disabled: Boolean,
  zoneLocked: Boolean,
})

const emit = defineEmits(['select-video', 'select-zone'])
const open = ref(false)
const videos = ref([])
const zones = ref([])
const loadingVideos = ref(false)
const loadingZones = ref(false)
const videoError = ref('')
const zoneError = ref('')
let zoneRequest = 0

const formatDate = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })

async function loadVideos() {
  if (loadingVideos.value) return
  loadingVideos.value = true
  videoError.value = ''
  try {
    videos.value = await listVideos()
  } catch (error) {
    videoError.value = error.message
  } finally {
    loadingVideos.value = false
  }
}

async function loadZones(videoId) {
  const request = ++zoneRequest
  zones.value = []
  zoneError.value = ''
  loadingZones.value = videoId !== null && open.value
  if (!loadingZones.value) return

  try {
    const result = await fetchVideoZones(videoId)
    if (request === zoneRequest) zones.value = result
  } catch (error) {
    if (request === zoneRequest) zoneError.value = error.message
  } finally {
    if (request === zoneRequest) loadingZones.value = false
  }
}

function selectVideo(event) {
  const video = videos.value.find(item => item.id === Number(event.target.value))
  if (video) emit('select-video', video)
}

function selectZone(event) {
  const zone = zones.value.find(item => item.id === Number(event.target.value))
  if (zone) emit('select-zone', zone)
}

function toggle(event) {
  open.value = event.currentTarget.open
  if (open.value) void loadVideos()
}

watch([open, () => props.videoId], ([, id]) => loadZones(id))
watch(() => props.zoneId, (id) => {
  if (id !== null && open.value && !loadingZones.value && !zones.value.some(zone => zone.id === id)) {
    void loadZones(props.videoId)
  }
})
</script>

<template>
  <details class="video-library" @toggle="toggle">
    <summary>Kayıtlı videolar ve bölgeler</summary>
    <div v-if="open" class="library-content">
      <p>Bir video ve kayıtlı bölgesini seçerek yeniden analiz başlatabilirsiniz.</p>
      <div class="library-fields">
        <div>
          <label for="library-video">Kayıtlı video</label>
          <select id="library-video" :value="videoId ?? ''" :disabled="disabled || loadingVideos" @change="selectVideo">
            <option disabled value="">Video seçin</option>
            <option v-for="video in videos" :key="video.id" :value="video.id">
              {{ video.filename }} · {{ formatDate.format(new Date(video.created_at)) }}
            </option>
          </select>
          <p v-if="loadingVideos" role="status">Videolar yükleniyor…</p>
          <p v-else-if="videoError" role="alert">{{ videoError }}</p>
          <p v-else-if="videos.length === 0">Henüz kayıtlı video yok.</p>
          <button class="btn outline" type="button" :disabled="loadingVideos" @click="loadVideos">
            Video listesini yenile
          </button>
        </div>
        <div v-if="videoId !== null">
          <label for="library-zone">Kayıtlı bölge</label>
          <select id="library-zone" :value="zoneId ?? ''"
            :disabled="disabled || zoneLocked || loadingZones" @change="selectZone">
            <option disabled value="">Bölge seçin</option>
            <option v-for="zone in zones" :key="zone.id" :value="zone.id">{{ zone.name }} · #{{ zone.id }}</option>
          </select>
          <p v-if="loadingZones" role="status">Bölgeler yükleniyor…</p>
          <template v-else-if="zoneError">
            <p role="alert">{{ zoneError }}</p>
            <button type="button" class="btn outline" @click="loadZones(videoId)">Bölgeleri tekrar yükle</button>
          </template>
          <p v-else-if="zones.length === 0">Bu videoda kayıtlı bölge yok. Aşağıda yeni bir bölge çizebilirsiniz.</p>
        </div>
      </div>
    </div>
  </details>
</template>

<style scoped>
.video-library { margin-bottom: 20px; border: 1px solid var(--line); border-radius: 6px; background: white; }
.video-library summary { padding: 12px 16px; cursor: pointer; font-weight: 700; }
.library-content { padding: 0 16px 16px; }
.library-content > p { margin: 0 0 12px; }
.library-fields { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 16px; }
.library-fields label { display: block; margin-bottom: 6px; font-weight: 700; }
.library-fields select { width: 100%; }
.library-fields button { margin-top: 10px; }
.library-fields p { margin: 8px 0 0; }
@media (max-width: 680px) {
  .library-fields { grid-template-columns: minmax(0,1fr); }
}
</style>
