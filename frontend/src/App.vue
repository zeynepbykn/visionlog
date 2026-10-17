<script setup>
import { ref } from 'vue'
import { checkHealth } from './services/api.js'

const status = ref('Henüz kontrol edilmedi.')
const checking = ref(false)

async function checkBackend() {
  checking.value = true
  try {
    const result = await checkHealth()
    status.value = `API yanıtı: ${result.status}. Veritabanı ve model kontrol edilmedi.`
  } catch {
    status.value = 'API bağlantısı kurulamadı. Backend açık mı?'
  } finally {
    checking.value = false
  }
}
</script>

<template>
  <main>
    <h1>VisionLog</h1>
    <p>Başlangıç iskeleti — video analizi henüz geliştirilmedi.</p>
    <button type="button" :disabled="checking" @click="checkBackend">
      {{ checking ? 'Kontrol ediliyor…' : 'Backend bağlantısını kontrol et' }}
    </button>
    <p role="status">{{ status }}</p>
  </main>
</template>
