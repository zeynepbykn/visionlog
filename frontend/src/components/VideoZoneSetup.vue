<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import { useProgressivePlayback } from '../composables/useProgressivePlayback.js'
import VideoLibrary from './VideoLibrary.vue'
import { createZone, getVideoContentUrl, uploadVideo } from '../services/api.js'
import { polygonsIntersect, polygonValidationError } from '../utils/polygon.js'

const props = defineProps({ analysisLocked: Boolean })
const emit = defineEmits(['video-selected', 'zone-changed', 'playback-time'])

const videoUrl = ref('')
const videoElement = ref(null)
const videoName = ref('')
const videoReady = ref(false)
const duration = ref(0)
const selectedFile = ref(null)
const uploadedVideoId = defineModel('videoId', { required: true })
const savedZoneId = defineModel('zoneId', { required: true })
const uploading = ref(false)
const saving = ref(false)
const restrictedEntry = ref(false)
const capacityEnabled = ref(false)
const maxPeople = ref('')
const points = ref([])
const drawing = ref(true)
const message = ref('')
const passageTarget = ref(null)
const passagePoints = ref({ start: [], destination: [] })
const passageAreas = [
  { key: 'start', label: 'Başlangıç alanı', color: '#92400e' },
  { key: 'destination', label: 'Varış alanı', color: '#6d28d9' },
]

const {
  analysisFrames, activeDetections, processedUntil, seekToEvidence, resetPlayback, onPlaybackProgress,
  onVideoPause, onVideoPlay, startProgressivePlayback, appendAnalysisFrames,
  finishProgressivePlayback,
} = useProgressivePlayback({
  videoElement, drawing, message,
  onTime: time => emit('playback-time', time),
})

const validCapacity = computed(() => Number.isSafeInteger(maxPeople.value) && maxPeople.value >= 0)
const hasRule = computed(() => restrictedEntry.value || capacityEnabled.value)
const saveHint = computed(() => {
  if (savedZoneId.value !== null || saving.value || uploading.value || !videoReady.value) return ''
  if (points.value.length < 3) return 'Videoda en az üç köşe seçin.'
  if (!hasRule.value) return 'En az bir kural seçin.'
  if (capacityEnabled.value && !validCapacity.value) return 'Kişi sınırını girin.'
  return ''
})

const canSaveZone = computed(() => videoReady.value && points.value.length >= 3 && hasRule.value
  && (!capacityEnabled.value || validCapacity.value) && savedZoneId.value === null
  && !props.analysisLocked && !saving.value && !uploading.value)

const activePoints = computed({
  get: () => passageTarget.value === null ? points.value : passagePoints.value[passageTarget.value],
  set(next) {
    if (passageTarget.value === null) points.value = next
    else passagePoints.value[passageTarget.value] = next
  },
})
const canEditDrawing = computed(() => videoReady.value && !props.analysisLocked
  && !saving.value && !uploading.value)
const canDraw = computed(() => canEditDrawing.value && drawing.value
  && (savedZoneId.value === null || passageTarget.value !== null))
const drawingLayers = computed(() => [
  { key: 'zone', points: points.value, color: '#0088e8', active: passageTarget.value === null },
  ...passageAreas.map(area => ({
    ...area,
    points: passagePoints.value[area.key],
    active: passageTarget.value === area.key,
  })),
])
const passageError = computed(() => {
  for (const { key, label } of passageAreas) {
    const vertices = passagePoints.value[key]
    if (!vertices.length) continue
    const error = polygonValidationError(vertices)
    if (error) return `${label} — ${error}`
  }
  const { start, destination } = passagePoints.value
  if (start.length && destination.length && polygonsIntersect(start, destination)) {
    return 'Başlangıç ve varış alanları çakışmamalı veya birbirine değmemelidir.'
  }
  return ''
})
const passageConfig = computed(() => {
  const { start, destination } = passagePoints.value
  if (passageTarget.value !== null || !start.length || !destination.length || passageError.value) return null
  return { start_polygon: start, destination_polygon: destination }
})
const hasAnyPassagePoint = computed(() =>
  passagePoints.value.start.length > 0 || passagePoints.value.destination.length > 0)
const passageBlocking = computed(() =>
  passageTarget.value !== null || Boolean(passageError.value)
  || (hasAnyPassagePoint.value && passageConfig.value === null))
const passageStatusText = computed(() => {
  if (passageError.value) return passageError.value
  if (passageTarget.value !== null) return "Çizimi tamamladıktan sonra 'Geçiş çizimini bitir' düğmesine tıklayın."
  if (hasAnyPassagePoint.value && passageConfig.value === null) {
    return 'Geçiş sayımı için hem başlangıç hem varış alanını çizin veya alanları temizleyin.'
  }
  if (passageConfig.value) return 'Geçiş alanları hazır; analizle birlikte sayım yapılacak.'
  return 'İsteğe bağlı: Başlangıç ve varış alanlarını ayrı ayrı çizin.'
})

function selectPassageArea(target) {
  if (!canEditDrawing.value || savedZoneId.value === null) return
  passageTarget.value = target
  videoElement.value?.pause()
  drawing.value = true
}

function finishPassageDrawing() {
  passageTarget.value = null
  drawing.value = false
}

function clearPassageAreas() {
  finishPassageDrawing()
  passagePoints.value = { start: [], destination: [] }
}

function newRegion() {
  if (props.analysisLocked || saving.value) return
  if (savedZoneId.value !== null) {
    resetPlayback()
    emit('zone-changed')
  }
  clearPassageAreas()
  savedZoneId.value = null
  points.value = []
  restrictedEntry.value = false
  capacityEnabled.value = false
  maxPeople.value = ''
  videoElement.value?.pause()
  drawing.value = true
  message.value = ''
}

function selectVideo(event) {
  const file = event.target.files?.[0]
  if (!file) return

  if (!file.name.toLowerCase().endsWith('.mp4')) {
    event.target.value = ''
    message.value = 'Yalnızca MP4 dosyası seçin.'
    return
  }

  if (!file.size || file.size > 500 * 1024 * 1024) {
    event.target.value = ''
    message.value = file.size ? 'Video boyutu 500 MiB sınırını aşıyor.' : 'Seçilen dosya boş.'
    return
  }

  openPreview(URL.createObjectURL(file), file.name, { file })
  message.value = 'Video açılınca bölgenin köşelerini seçin.'
  event.target.value = ''
}

function releasePreview() {
  if (videoUrl.value.startsWith('blob:')) URL.revokeObjectURL(videoUrl.value)
}

function openPreview(url, name, { file = null, videoId = null } = {}) {
  releasePreview()
  resetPlayback()
  emit('video-selected')
  videoUrl.value = url
  videoName.value = name
  videoReady.value = false
  duration.value = 0
  selectedFile.value = file
  uploadedVideoId.value = videoId
  savedZoneId.value = null
  clearPassageAreas()
  points.value = []
  restrictedEntry.value = false
  capacityEnabled.value = false
  maxPeople.value = ''
  drawing.value = true
}

function selectSavedVideo(video) {
  if (uploading.value || saving.value || video.id === uploadedVideoId.value) return
  openPreview(getVideoContentUrl(video.id), video.filename, { videoId: video.id })
  message.value = 'Kayıtlı bir bölge seçin veya yeni bir bölge çizin.'
}

function selectSavedZone(zone) {
  if (uploading.value || saving.value || props.analysisLocked
    || zone.video_id !== uploadedVideoId.value || zone.id === savedZoneId.value) return

  resetPlayback()
  emit('zone-changed')
  points.value = zone.points
  restrictedEntry.value = zone.restricted_entry_enabled
  capacityEnabled.value = zone.max_people !== null
  maxPeople.value = zone.max_people ?? ''
  savedZoneId.value = zone.id
  clearPassageAreas()
  message.value = 'Kayıtlı bölge seçildi. Analizi başlatabilirsiniz.'
}

async function uploadSelectedVideo() {
  if (!selectedFile.value || !videoReady.value || uploading.value) return

  uploading.value = true
  message.value = 'Video sunucuya yükleniyor.'
  try {
    const video = await uploadVideo(selectedFile.value)
    if (!Number.isInteger(video?.id)) throw new Error('Sunucu video kimliği döndürmedi.')
    uploadedVideoId.value = video.id
    message.value = 'Video yüklendi. Bölgeyi kaydedebilirsiniz.'
    return video.id
  } catch (error) {
    message.value = `Video yüklenemedi: ${error.message}`
  } finally {
    uploading.value = false
  }
}

async function saveZone() {
  if (!canSaveZone.value) return
  const polygonError = polygonValidationError(points.value)
  if (polygonError) {
    message.value = polygonError
    return
  }

  saving.value = true
  try {
    const videoId = uploadedVideoId.value ?? await uploadSelectedVideo()
    if (videoId == null) return

    message.value = 'Bölge sunucuya kaydediliyor.'
    const zone = await createZone(videoId, {
      name: 'Bölge',
      points: points.value,
      restricted_entry_enabled: restrictedEntry.value,
      max_people: capacityEnabled.value ? maxPeople.value : null,
    })
    if (!Number.isInteger(zone?.id)) throw new Error('Sunucu bölge kimliği döndürmedi.')
    savedZoneId.value = zone.id
    drawing.value = false
    message.value = 'Bölge kaydedildi.'
  } catch (error) {
    message.value = `Bölge kaydedilemedi: ${error.message}`
  } finally {
    saving.value = false
  }
}

function addPoint(event) {
  if (!canDraw.value) return

  const bounds = event.currentTarget.getBoundingClientRect()
  if (!bounds.width || !bounds.height) return

  // Tıklamayı videonun sol üstüne göre 0-1 aralığına çevir.
  const rawX = (event.clientX - bounds.left) / bounds.width
  const rawY = (event.clientY - bounds.top) / bounds.height
  const x = Number(Math.min(1, Math.max(0, rawX)).toFixed(4))
  const y = Number(Math.min(1, Math.max(0, rawY)).toFixed(4))
  if (activePoints.value.some(([px, py]) => px === x && py === y)) {
    message.value = 'Bu köşe zaten seçildi; başka bir konum seçin.'
    return
  }

  activePoints.value = [...activePoints.value, [x, y]]
  message.value = ''
}

function undoPoint() {
  if (!canDraw.value) return
  activePoints.value = activePoints.value.slice(0, -1)
  message.value = ''
}

function toggleDrawing() {
  if (!drawing.value) videoElement.value?.pause()
  drawing.value = !drawing.value
}

defineExpose({
  duration, processedUntil, seekToEvidence, startProgressivePlayback, appendAnalysisFrames,
  finishProgressivePlayback, passageConfig, passageBlocking,
})

onBeforeUnmount(releasePreview)
</script>

<template>
  <section aria-labelledby="zone-title">
    <VideoLibrary
      :video-id="uploadedVideoId"
      :zone-id="savedZoneId"
      :disabled="uploading || saving"
      :zone-locked="analysisLocked"
      @select-video="selectSavedVideo"
      @select-zone="selectSavedZone"
    />
    <div class="video-heading" :class="{ 'upload-start': !videoUrl }">
      <div>
        <h2 id="zone-title">{{ videoName || 'Kamera kaydınızı seçin' }}</h2>
        <p v-if="!videoUrl">MP4 · En fazla 500 MiB</p>
      </div>
      <label class="btn file-picker" :class="{ outline: videoUrl }">
        {{ videoUrl ? 'Videoyu değiştir' : 'Video seç' }}
        <input id="video-file" type="file" accept=".mp4,video/mp4" :disabled="uploading || saving" @change="selectVideo" />
      </label>
    </div>
    <p v-if="!videoUrl && message" role="alert">{{ message }}</p>

    <div v-if="videoUrl" class="zone-layout">
      <div class="zone-video">
        <div class="video-frame">
          <video
            :key="videoUrl"
            ref="videoElement"
            :src="videoUrl"
            preload="auto"
            muted
            :controls="!drawing"
            playsinline
            @loadedmetadata="duration = $event.target.duration"
            @loadeddata="videoReady = true"
            @timeupdate="onPlaybackProgress"
            @seeked="onPlaybackProgress"
            @pause="onVideoPause"
            @play="onVideoPlay"
            @error="videoReady = false; duration = 0; message = 'Video önizlemesi açılamadı.'"
          />
          <svg
            class="zone-layer"
            :class="{ inactive: !canDraw }"
            viewBox="0 0 1 1"
            preserveAspectRatio="none"
            role="img"
            aria-label="Video üzerinde bölge köşeleri seçme alanı"
            @click="addPoint"
          >
            <g v-for="layer in drawingLayers" :key="layer.key">
              <polygon v-if="layer.points.length >= 3"
                :points="layer.points.map(([x, y]) => `${x},${y}`).join(' ')"
                :fill="layer.color" fill-opacity="0.20" :stroke="layer.color" stroke-width="0.004" />
              <polyline v-else-if="layer.points.length"
                :points="layer.points.map(([x, y]) => `${x},${y}`).join(' ')"
                fill="none" :stroke="layer.color" stroke-width="0.004" />
              <template v-if="layer.active && drawing">
                <circle v-for="([x, y], index) in layer.points" :key="index"
                  :cx="x" :cy="y" r="0.009" :fill="layer.color" />
              </template>
            </g>
            <g v-for="(person, index) in activeDetections" :key="index">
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
        <div v-if="savedZoneId === null || passageTarget !== null" class="drawing-tools">
          <span>{{ drawing ? activePoints.length + ' köşe' : 'Oynatma denetimleri açık' }}</span>
          <button class="btn outline" type="button" :disabled="!canEditDrawing" @click="toggleDrawing">
            {{ drawing ? 'Video karesini seç' : 'Çizime dön' }}
          </button>
          <button v-if="drawing" class="btn outline" type="button" :disabled="!activePoints.length || !canDraw" @click="undoPoint">
            Son köşeyi geri al
          </button>
        </div>
        <p v-if="analysisFrames.length" class="video-legend">Kırmızı: bölge içinde. Yeşil: bölge dışında.</p>
      </div>

      <div class="zone-config">
        <template v-if="savedZoneId === null">
          <h3>Bölge kuralları</h3>
          <p>Köşeleri video üzerinde sırayla seçin. Çokgen otomatik kapanır.</p>
          <fieldset :disabled="analysisLocked || saving">
            <label class="rule-option">
              <input v-model="restrictedEntry" type="checkbox" />
              <span>Yasaklı alan</span>
            </label>
            <label class="rule-option">
              <input v-model="capacityEnabled" type="checkbox" />
              <span>Kişi sınırı</span>
            </label>
            <label v-if="capacityEnabled" class="capacity-field">
              En fazla kaç kişi?
              <input v-model.number="maxPeople" type="number" min="0" step="1" inputmode="numeric" />
            </label>
          </fieldset>
          <button class="btn" type="button" :disabled="!canSaveZone" :aria-describedby="saveHint ? 'zone-save-hint' : undefined" @click="saveZone">
            {{ saving ? 'Kaydediliyor…' : 'Bölgeyi kaydet' }}
          </button>
          <p v-if="saveHint" id="zone-save-hint">{{ saveHint }}</p>
        </template>
        <template v-else>
          <h3>Bölge #{{ savedZoneId }}</h3>
          <ul class="saved-rules">
            <li v-if="restrictedEntry">Yasaklı alan</li>
            <li v-if="capacityEnabled">En fazla {{ maxPeople }} kişi</li>
          </ul>
          <fieldset :disabled="!canEditDrawing" aria-describedby="passage-drawing-status">
            <legend>Geçiş alanları</legend>
            <button v-for="area in passageAreas" :key="area.key" class="btn outline" type="button"
              :aria-pressed="passageTarget === area.key" @click="selectPassageArea(area.key)">
              <span class="area-color" :style="{ backgroundColor: area.color }" aria-hidden="true"></span>
              {{ area.label }} ({{ passagePoints[area.key].length }} köşe)
            </button>
            <button v-if="passageTarget !== null" class="btn outline" type="button" @click="finishPassageDrawing">
              Geçiş çizimini bitir
            </button>
            <button v-if="passagePoints.start.length || passagePoints.destination.length" class="btn outline" type="button"
              @click="clearPassageAreas">Geçiş alanlarını temizle</button>
          </fieldset>
          <p id="passage-drawing-status" role="status">
            {{ passageStatusText }}
          </p>
          <slot name="analysis" />
          <button class="btn outline" type="button" :disabled="analysisLocked" @click="newRegion">Yeni bölge çiz</button>
        </template>
        <p v-if="message" role="status">{{ message }}</p>
      </div>
    </div>

  </section>
</template>

<style scoped>
.video-heading { display: flex; justify-content: space-between; align-items: center; gap: 16px; margin-bottom: 18px; }
.video-heading h2 { overflow-wrap: anywhere; }
.video-heading .file-picker { flex-shrink: 0; }
.upload-start { display: grid; justify-items: center; text-align: center; padding-block: 42px; margin: 0; }
.upload-start p, .zone-config p { margin: 6px 0 0; }
.zone-layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(265px, 320px); align-items: start; gap: 20px; }
.video-frame { position: relative; border-radius: 8px; overflow: hidden; background: var(--navy); }
video { display: block; width: 100%; height: auto; }
.zone-layer { position: absolute; inset: 0; width: 100%; height: 100%; cursor: crosshair; }
.zone-layer.inactive { pointer-events: none; }
.drawing-tools { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; padding-top: 12px; }
.drawing-tools span { margin-right: auto; }
.drawing-tools button { font-size: .875rem; padding: 7px 10px; }
.zone-layout button.outline:not(:disabled) { background: white; color: var(--accent-dark); border-color: var(--line); }
.zone-layout button.outline:hover:not(:disabled) { background: var(--tint); }
.video-legend, .drawing-tools span { color: var(--muted); font-size: .875rem; }
.zone-config { padding: 20px; background: white; border: 1px solid var(--line); border-radius: 8px; }
.zone-config fieldset { display: grid; gap: 8px; border: 0; padding: 0; margin: 16px 0; min-width: 0; }
.rule-option { display: flex; align-items: center; gap: 10px; padding: 10px 12px; border: 1px solid var(--line); border-radius: 6px; cursor: pointer; }
.rule-option:has(:checked) { border-color: var(--accent); background: var(--tint); }
.rule-option input { width: 1rem; height: 1rem; margin: 0; accent-color: var(--accent); }
.capacity-field { display: grid; gap: 6px; font-size: .9rem; padding: 4px 0 0; }
.capacity-field input, .zone-config :deep(button) { width: 100%; }
.zone-layout :deep(button:disabled) { background: #edf2f8; color: #63768d; border-color: var(--line); }
.zone-config > button.outline { margin-top: 8px; }
.saved-rules { padding-left: 1.2rem; }
.area-color { display: inline-block; width: 0.75rem; height: 0.75rem; border-radius: 2px; }
.zone-layout button.outline[aria-pressed="true"]:not(:disabled) { border-color: var(--accent); background: var(--tint); }
.file-picker { position: relative; overflow: hidden; }
.file-picker:focus-within { outline: 2px solid var(--accent); outline-offset: 4px; }
.file-picker input { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; }
.file-picker:has(:disabled) { opacity: .6; }
@media (max-width: 880px) {
  .zone-layout { grid-template-columns: minmax(0, 1fr); }
  .video-heading { flex-wrap: wrap; }
}
</style>
