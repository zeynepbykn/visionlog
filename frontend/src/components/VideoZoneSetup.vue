<script setup>
import { onBeforeUnmount, ref } from 'vue'

const emit = defineEmits(['video-selected', 'zone-updated'])

const videoUrl = ref('')
const videoName = ref('')
const videoReady = ref(false)
const points = ref([])
const message = ref('Önizleme için bir MP4 dosyası seçin.')

function updatePoints(nextPoints) {
  points.value = nextPoints
  emit('zone-updated', nextPoints)
}

function selectVideo(event) {
  const file = event.target.files?.[0]
  if (!file) return

  if (!file.name.toLowerCase().endsWith('.mp4')) {
    event.target.value = ''
    message.value = 'Yalnızca MP4 dosyası seçin.'
    return
  }

  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
  videoUrl.value = URL.createObjectURL(file)
  videoName.value = file.name
  videoReady.value = false
  updatePoints([])
  message.value = 'Video hazırlanıyor. Görüntü açılınca bölgenin köşelerine tıklayın.'
  emit('video-selected', file)
  event.target.value = ''
}

function addPoint(event) {
  if (!videoReady.value) return

  const bounds = event.currentTarget.getBoundingClientRect()
  if (!bounds.width || !bounds.height) return

  // Tıklamayı videonun sol üstüne göre 0-1 aralığına çevir.
  const rawX = (event.clientX - bounds.left) / bounds.width
  const rawY = (event.clientY - bounds.top) / bounds.height
  const x = Number(Math.min(1, Math.max(0, rawX)).toFixed(4))
  const y = Number(Math.min(1, Math.max(0, rawY)).toFixed(4))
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
  updatePoints([])
  message.value = 'Bölge temizlendi. Yeni köşeler seçebilirsiniz.'
}

onBeforeUnmount(() => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
})
</script>

<template>
  <section aria-labelledby="zone-title">
    <h2 id="zone-title">Video seç ve bölge çiz</h2>
    <p>Bu ekranda dosya yalnızca yerel olarak önizlenir; henüz sunucuya yüklenmez.</p>

    <label for="video-file">MP4 video</label>
    <input id="video-file" type="file" accept=".mp4,video/mp4" @change="selectVideo" />

    <div v-if="videoUrl" class="preview">
      <p>{{ videoName }}</p>
      <div class="video-frame">
        <video
          :src="videoUrl"
          preload="metadata"
          muted
          playsinline
          @loadeddata="videoReady = true"
          @error="message = 'Video önizlemesi açılamadı.'"
        />
        <svg
          class="zone-layer"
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
        </svg>
      </div>
    </div>

    <button type="button" :disabled="points.length === 0" @click="clearPoints">
      Bölgeyi temizle
    </button>
    <p role="status">{{ message }}</p>
    <p v-if="points.length">Köşeler: {{ JSON.stringify(points) }}</p>
  </section>
</template>

<style scoped>
.preview { max-width: 720px; }
.video-frame { position: relative; }
video { display: block; width: 100%; height: auto; }
.zone-layer { position: absolute; inset: 0; width: 100%; height: 100%; cursor: crosshair; }
button { margin-top: 1rem; }
</style>
