<script setup>
import { onBeforeUnmount, ref } from 'vue'
import { createZone, uploadVideo } from '../services/api.js'
import { polygonValidationError } from '../utils/polygon.js'

const emit = defineEmits(['video-selected', 'video-uploaded', 'zone-updated', 'zone-saved', 'playback-time'])

const videoUrl = ref('')
const videoElement = ref(null)
const videoName = ref('')
const videoReady = ref(false)
const selectedFile = ref(null)
const uploadedVideoId = ref(null)
const savedZoneId = ref(null)
const uploading = ref(false)
const saving = ref(false)
const zoneName = ref('')
const points = ref([])
const shape = ref('rectangle')
const rectangleStart = ref(null)
const drawing = ref(true)
const analysisFrames = ref([])
const activeDetections = ref([])
const waitingForAnalysis = ref(false)
let progressive = false
let analysisFinished = false
let userPaused = false
let programmaticPauses = 0
const message = ref('Önizleme için bir MP4 dosyası seçin.')

function updatePoints(nextPoints) {
  points.value = nextPoints
  markZoneChanged()
}

function markZoneChanged() {
  if (savedZoneId.value !== null) message.value = 'Analiz için bölgeyi yeniden kaydedin.'
  savedZoneId.value = null
  emit('zone-updated', points.value)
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

  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
  videoUrl.value = URL.createObjectURL(file)
  videoName.value = file.name
  videoReady.value = false
  selectedFile.value = file
  uploadedVideoId.value = null
  savedZoneId.value = null
  zoneName.value = ''
  rectangleStart.value = null
  drawing.value = true
  analysisFrames.value = []
  activeDetections.value = []
  progressive = false
  analysisFinished = false
  waitingForAnalysis.value = false
  userPaused = false
  programmaticPauses = 0
  updatePoints([])
  message.value = 'Video açılınca bölgenin karşılıklı iki köşesine tıklayın.'
  emit('video-selected', file)
  event.target.value = ''
}

async function uploadSelectedVideo() {
  if (!selectedFile.value || !videoReady.value || uploading.value) return

  uploading.value = true
  message.value = 'Video sunucuya yükleniyor.'
  try {
    const video = await uploadVideo(selectedFile.value)
    if (!Number.isInteger(video?.id)) throw new Error('Sunucu video kimliği döndürmedi.')
    uploadedVideoId.value = video.id
    emit('video-uploaded', video)
    message.value = `Video sunucuya yüklendi (kimlik: ${video.id}). Bölgeyi kaydedebilirsiniz.`
  } catch (error) {
    message.value = `Video yüklenemedi: ${error.message}`
  } finally {
    uploading.value = false
  }
}

async function saveZone() {
  const name = zoneName.value.trim()
  if (uploadedVideoId.value === null || savedZoneId.value !== null || saving.value) return
  if (!name) {
    message.value = 'Bölgeye bir ad verin.'
    return
  }
  const polygonError = polygonValidationError(points.value)
  if (polygonError) {
    message.value = polygonError
    return
  }

  saving.value = true
  message.value = 'Bölge sunucuya kaydediliyor.'
  try {
    const zone = await createZone(uploadedVideoId.value, name, points.value)
    if (!Number.isInteger(zone?.id)) throw new Error('Sunucu bölge kimliği döndürmedi.')
    savedZoneId.value = zone.id
    emit('zone-saved', zone)
    message.value = `Bölge kaydedildi (kimlik: ${zone.id}).`
  } catch (error) {
    message.value = `Bölge kaydedilemedi: ${error.message}`
  } finally {
    saving.value = false
  }
}

function addPoint(event) {
  if (!videoReady.value || saving.value || !drawing.value || savedZoneId.value !== null) return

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

function startProgressivePlayback() {
  drawing.value = false
  analysisFrames.value = []
  activeDetections.value = []
  progressive = true
  analysisFinished = false
  userPaused = false
  waitingForAnalysis.value = true
  if (videoElement.value) {
    pauseVideo()
    videoElement.value.currentTime = 0
  }
  emit('playback-time', 0)
  message.value = 'Analiz başladı. Video ilk işlenen kareleri bekliyor.'
}

function updateActiveDetections() {
  const frames = analysisFrames.value
  if (!videoElement.value || frames.length === 0) {
    activeDetections.value = []
    return
  }
  const time = videoElement.value.currentTime
  let low = 0
  let high = frames.length
  while (low < high) {
    const middle = Math.floor((low + high) / 2)
    if (frames[middle].timestamp_s < time) low = middle + 1
    else high = middle
  }
  const previous = frames[Math.max(0, low - 1)]
  const next = frames[Math.min(low, frames.length - 1)]
  const closest = Math.abs(previous.timestamp_s - time) <= Math.abs(next.timestamp_s - time) ? previous : next
  activeDetections.value = Math.abs(closest.timestamp_s - time) <= 0.15 ? closest.detections : []
}

function latestFrameTime() {
  return analysisFrames.value.at(-1)?.timestamp_s ?? -1
}

function pauseVideo() {
  const video = videoElement.value
  if (video && !video.paused) {
    programmaticPauses += 1
    video.pause()
  }
}

function pauseAtProcessedFrame() {
  const video = videoElement.value
  if (!video || !progressive || analysisFinished) return
  if (analysisFrames.value.length === 0) {
    waitingForAnalysis.value = true
    pauseVideo()
    if (video.currentTime > 0) video.currentTime = 0
    return
  }
  const limit = latestFrameTime()
  if (video.currentTime >= limit) {
    waitingForAnalysis.value = true
    pauseVideo()
    if (video.currentTime > limit + 0.05) video.currentTime = limit
    message.value = 'Video analiz edilen son karede bekliyor; yeni kareler gelince devam edecek.'
  }
}

function onPlaybackProgress() {
  updateActiveDetections()
  emit('playback-time', videoElement.value?.currentTime ?? 0)
  pauseAtProcessedFrame()
}

function onVideoPause() {
  if (programmaticPauses > 0) {
    programmaticPauses -= 1
  } else if (progressive) {
    userPaused = true
  }
}

function onVideoPlay() {
  if (!progressive) return
  userPaused = false
  waitingForAnalysis.value = false
  pauseAtProcessedFrame()
}

async function resumeWhenReady() {
  const video = videoElement.value
  if (!video || !progressive || !waitingForAnalysis.value || userPaused) return
  if (!analysisFinished && latestFrameTime() <= video.currentTime + 0.1) return
  waitingForAnalysis.value = false
  try {
    await video.play()
    message.value = analysisFinished
      ? 'Analiz tamamlandı. Video kalan kareleri oynatıyor.'
      : 'Video işlenen karelere göre oynuyor; kırmızı kutu çizilen bölgedeki kişiyi gösterir.'
  } catch {
    message.value = 'Video otomatik oynatılamadı. Oynatma düğmesine basın.'
  }
}

function appendAnalysisFrames(frames) {
  if (!progressive || !Array.isArray(frames) || frames.length === 0) return
  analysisFrames.value.push(...frames)
  updateActiveDetections()
  void resumeWhenReady()
}

function finishProgressivePlayback(status) {
  analysisFinished = true
  if (status === 'completed') void resumeWhenReady()
  else {
    waitingForAnalysis.value = false
    pauseVideo()
    message.value = 'Analiz tamamlanamadı; video durduruldu.'
  }
}

defineExpose({ startProgressivePlayback, appendAnalysisFrames, finishProgressivePlayback })

onBeforeUnmount(() => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
})
</script>

<template>
  <section aria-labelledby="zone-title">
    <h2 id="zone-title">Video seç ve bölge çiz</h2>
    <p>Video seçildiğinde yerel önizleme açılır. Oynatmak için çizim modunu kapatın; analiz sunucuda ayrıca çalışır.</p>

    <label for="video-file">MP4 video</label>
    <input id="video-file" type="file" accept=".mp4,video/mp4" :disabled="uploading || saving" @change="selectVideo" />
    <button type="button" :disabled="!selectedFile || !videoReady || uploadedVideoId !== null || uploading || saving" @click="uploadSelectedVideo">
      {{ uploading ? 'Yükleniyor…' : 'Videoyu yükle' }}
    </button>
    <p v-if="uploadedVideoId !== null">Sunucudaki video kimliği: {{ uploadedVideoId }}</p>

    <div v-if="videoUrl" class="preview">
      <p>{{ videoName }}</p>
      <label for="shape-mode">Bölge şekli</label>
      <select id="shape-mode" :value="shape" :disabled="saving || savedZoneId !== null" @change="changeShape">
        <option value="rectangle">Dikdörtgen (iki köşe)</option>
        <option value="polygon">Çokgen (köşeleri sırayla seç)</option>
      </select>
      <button type="button" @click="drawing = !drawing">
        {{ drawing ? 'Oynatma kontrollerini aç' : 'Bölge çizmeye dön' }}
      </button>
      <p>{{ drawing ? (shape === 'rectangle' ? 'Bölgenin karşılıklı iki köşesine tıklayın.' : 'Köşeleri sırayla seçin; son köşe ilkine otomatik bağlanır.') : 'Oynatma denetimleri açık. Çizime dönmek için düğmeye basın.' }}</p>
      <p v-if="analysisFrames.length">Kırmızı kutu: çizilen bölgede. Yeşil kutu: bu bölgenin dışında; genel güvenlik değerlendirmesi değildir.</p>
      <div class="video-frame">
        <video
          ref="videoElement"
          :src="videoUrl"
          preload="auto"
          muted
          controls
          playsinline
          @loadeddata="videoReady = true"
          @timeupdate="onPlaybackProgress"
          @seeked="onPlaybackProgress"
          @pause="onVideoPause"
          @play="onVideoPlay"
          @error="videoReady = false; message = 'Video önizlemesi açılamadı.'"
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

    <button type="button" :disabled="points.length === 0 || saving" @click="clearPoints">
      Bölgeyi temizle
    </button>
    <label for="zone-name">Bölge adı</label>
    <input id="zone-name" v-model="zoneName" type="text" :disabled="saving" @input="markZoneChanged" />
    <button type="button" :disabled="uploadedVideoId === null || savedZoneId !== null || points.length < 3 || saving || uploading" @click="saveZone">
      {{ saving ? 'Kaydediliyor…' : 'Bölgeyi kaydet' }}
    </button>
    <p v-if="savedZoneId !== null">Sunucudaki bölge kimliği: {{ savedZoneId }}</p>
    <p role="status">{{ message }}</p>
    <p v-if="points.length">Köşeler: {{ JSON.stringify(points) }}</p>
  </section>
</template>

<style scoped>
.preview { max-width: 720px; }
.video-frame { position: relative; }
video { display: block; width: 100%; height: auto; }
.zone-layer { position: absolute; inset: 0; width: 100%; height: 100%; cursor: crosshair; }
.zone-layer.inactive { pointer-events: none; }
button { margin-top: 1rem; }
</style>
