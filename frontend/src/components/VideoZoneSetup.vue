<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import { useProgressivePlayback } from '../composables/useProgressivePlayback.js'
import VideoLibrary from './VideoLibrary.vue'
import { createZone, getVideoContentUrl, uploadVideo } from '../services/api.js'
import { polygonValidationError } from '../utils/polygon.js'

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
const zoneName = ref('')
const points = ref([])
const shape = ref('rectangle')
const rectangleStart = ref(null)
const drawing = ref(true)
const message = ref('')

const {
  analysisFrames, activeDetections, processedUntil, seekToEvidence, resetPlayback, onPlaybackProgress,
  onVideoPause, onVideoPlay, startProgressivePlayback, appendAnalysisFrames,
  finishProgressivePlayback,
} = useProgressivePlayback({
  videoElement, drawing, message,
  onTime: time => emit('playback-time', time),
})

const saveHint = computed(() => {
  if (saving.value || uploading.value) return ''
  if (savedZoneId.value !== null) return 'Bölge kaydedildi. Analizi başlatabilirsiniz.'
  if (points.value.length < 3) {
    return shape.value === 'rectangle'
      ? 'Dikdörtgenin karşılıklı iki köşesini seçin.'
      : 'Çokgen için en az üç farklı köşe seçin.'
  }
  if (!zoneName.value.trim()) return 'Bölgeye bir ad verin.'
  if (uploadedVideoId.value === null) return 'Bölgeyi kaydederken video da yüklenecek.'
  return ''
})

const canSaveZone = computed(() => videoReady.value && points.value.length >= 3
  && !!zoneName.value.trim() && savedZoneId.value === null && !props.analysisLocked && !saving.value && !uploading.value)

function updatePoints(nextPoints) {
  points.value = nextPoints
  markZoneChanged()
}

function markZoneChanged() {
  if (savedZoneId.value !== null) {
    message.value = 'Analiz için bölgeyi yeniden kaydedin.'
    resetPlayback()
    emit('zone-changed')
  }
  savedZoneId.value = null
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
  zoneName.value = ''
  points.value = []
  rectangleStart.value = null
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
  rectangleStart.value = null
  points.value = zone.points
  zoneName.value = zone.name
  savedZoneId.value = zone.id
  drawing.value = false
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
  const name = zoneName.value.trim()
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
    const zone = await createZone(videoId, name, points.value)
    if (!Number.isInteger(zone?.id)) throw new Error('Sunucu bölge kimliği döndürmedi.')
    savedZoneId.value = zone.id
    message.value = 'Bölge kaydedildi. Analizi başlatabilirsiniz.'
  } catch (error) {
    message.value = `Bölge kaydedilemedi: ${error.message}`
  } finally {
    saving.value = false
  }
}

function addPoint(event) {
  if (props.analysisLocked || !videoReady.value || saving.value || !drawing.value || savedZoneId.value !== null) return

  const bounds = event.currentTarget.getBoundingClientRect()
  if (!bounds.width || !bounds.height) return

  // Tıklamayı videonun sol üstüne göre 0-1 aralığına çevir.
  const rawX = (event.clientX - bounds.left) / bounds.width
  const rawY = (event.clientY - bounds.top) / bounds.height
  const x = Number(Math.min(1, Math.max(0, rawX)).toFixed(4))
  const y = Number(Math.min(1, Math.max(0, rawY)).toFixed(4))
  if (shape.value === 'rectangle') {
    if (!rectangleStart.value) {
      rectangleStart.value = [x, y]
      updatePoints([])
      message.value = 'İlk köşe seçildi. Şimdi karşı köşeye tıklayın.'
      return
    }
    const [startX, startY] = rectangleStart.value
    rectangleStart.value = null
    if (startX === x || startY === y) {
      message.value = 'Bölgenin genişliği ve yüksekliği sıfırdan büyük olmalı; yeniden başlayın.'
      return
    }
    const left = Math.min(startX, x)
    const right = Math.max(startX, x)
    const top = Math.min(startY, y)
    const bottom = Math.max(startY, y)
    updatePoints([[left, top], [right, top], [right, bottom], [left, bottom]])
    message.value = 'Dikdörtgen hazır. Adını yazıp bölgeyi kaydedin.'
    return
  }
  if (points.value.some(([px, py]) => px === x && py === y)) {
    message.value = 'Bu köşe zaten seçildi; başka bir konum seçin.'
    return
  }

  const nextPoints = [...points.value, [x, y]]
  updatePoints(nextPoints)
  message.value = nextPoints.length < 3
    ? 'Bölge oluşturmak için en az üç farklı köşe seçin.'
    : 'En az üç farklı köşe seçildi; bölge sunucuda henüz doğrulanıp kaydedilmedi.'
}

function clearPoints() {
  rectangleStart.value = null
  updatePoints([])
  message.value = 'Bölge temizlendi. Yeniden çizebilirsiniz.'
}

function changeShape(event) {
  shape.value = event.target.value
  clearPoints()
}

defineExpose({ duration, processedUntil, seekToEvidence, startProgressivePlayback, appendAnalysisFrames, finishProgressivePlayback })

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
    <div :class="{ 'upload-start': !videoUrl }">
      <svg v-if="!videoUrl" width="72" height="62" viewBox="0 0 72 62" aria-hidden="true">
        <rect x="10" y="5" width="52" height="42" rx="4" style="fill: var(--accent-light)" transform="rotate(-9 36 26)" />
        <rect x="8" y="12" width="56" height="42" rx="4" fill="white" style="stroke: var(--accent)" stroke-width="2" />
        <path d="M30 24v18l15-9Z" style="fill: var(--accent)" />
      </svg>
      <h2 id="zone-title">{{ videoName || 'Kamera kaydınızı seçin' }}</h2>
      <p v-if="!videoUrl">MP4 · En fazla 500 MiB</p>
      <div class="tools">
        <label class="btn file-picker" :class="{ outline: videoUrl }">
          {{ videoUrl ? 'Videoyu değiştir' : 'Video seç' }}
          <input id="video-file" type="file" accept=".mp4,video/mp4" :disabled="uploading || saving" @change="selectVideo" />
        </label>
        <button v-if="videoUrl && uploadedVideoId === null" type="button"
          :disabled="!videoReady || uploading || saving" @click="uploadSelectedVideo">
          {{ uploading ? 'Yükleniyor…' : 'Videoyu yükle' }}
        </button>
      </div>
    </div>

    <div v-if="videoUrl" class="preview">
      <div class="tools">
        <div class="zone-field">
          <label for="shape-mode">Bölge şekli</label>
          <select id="shape-mode" :value="shape" :disabled="analysisLocked || saving || savedZoneId !== null" @change="changeShape">
            <option value="rectangle">Dikdörtgen</option>
            <option value="polygon">Çokgen</option>
          </select>
        </div>
        <button type="button" :disabled="analysisLocked" @click="drawing = !drawing">
          {{ drawing ? 'Oynatma kontrollerini aç' : 'Bölge çizmeye dön' }}
        </button>
      </div>
      <p>{{ drawing ? (shape === 'rectangle' ? 'Bölgenin karşılıklı iki köşesine tıklayın.' : 'Köşeleri sırayla seçin; son köşe ilkine otomatik bağlanır.') : 'Oynatma denetimleri açık. Çizime dönmek için düğmeye basın.' }}</p>
      <p v-if="analysisFrames.length">Kırmızı kutu: çizilen bölgede. Yeşil kutu: bu bölgenin dışında; genel güvenlik değerlendirmesi değildir.</p>
      <div class="video-frame">
        <video
          :key="videoUrl"
          ref="videoElement"
          :src="videoUrl"
          preload="auto"
          muted
          controls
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
          :class="{ inactive: !drawing }"
          viewBox="0 0 1 1"
          preserveAspectRatio="none"
          role="img"
          aria-label="Video üzerinde bölge köşeleri seçme alanı"
          @click="addPoint"
        >
          <polygon
            v-if="points.length >= 3"
            :points="points.map(([x, y]) => `${x},${y}`).join(' ')"
            fill="rgba(0, 145, 255, 0.20)"
            stroke="#0088e8"
            stroke-width="0.004"
          />
          <circle
            v-for="([x, y], index) in points"
            :key="index"
            :cx="x"
            :cy="y"
            r="0.009"
            fill="#0054a6"
          />
          <circle v-if="rectangleStart" :cx="rectangleStart[0]" :cy="rectangleStart[1]" r="0.009" fill="#ff8a00" />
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
    </div>

    <div v-if="videoUrl" class="tools zone-actions">
      <div class="zone-field">
        <label for="zone-name">Bölge adı</label>
        <input id="zone-name" v-model="zoneName" type="text" :disabled="analysisLocked || saving" @input="markZoneChanged" />
      </div>
      <button type="button" :disabled="analysisLocked || points.length === 0 || saving" @click="clearPoints">
        Bölgeyi temizle
      </button>
      <button type="button" :disabled="!canSaveZone" :aria-describedby="saveHint && saveHint !== message ? 'zone-save-hint' : undefined" @click="saveZone">
        {{ saving ? 'Kaydediliyor…' : 'Bölgeyi kaydet' }}
      </button>
    </div>
    <p v-if="videoUrl && saveHint && saveHint !== message" id="zone-save-hint">{{ saveHint }}</p>
    <p v-if="message" role="status">{{ message }}</p>

  </section>
</template>

<style scoped>
.preview { max-width: 720px; }
.video-frame { position: relative; border-radius: 6px; overflow: hidden; background: var(--navy); }
.zone-field { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.zone-actions { max-width: 960px; margin-inline: auto; }
@media (max-width: 760px) {
  .zone-field { display: grid; }
}
video { display: block; width: 100%; height: auto; }
.zone-layer { position: absolute; inset: 0; width: 100%; height: 100%; cursor: crosshair; }
.zone-layer.inactive { pointer-events: none; }
h2 { overflow-wrap: anywhere; }
.upload-start { text-align: center; padding-block: 44px; }
.upload-start svg { margin-bottom: 16px; }
.upload-start .tools { justify-content: center; }
.file-picker { position: relative; overflow: hidden; padding: 14px 28px; }
.file-picker:focus-within { outline: 2px solid var(--accent); outline-offset: 4px; }
.file-picker input { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; }
.file-picker:has(:disabled) { opacity: .6; }
</style>
