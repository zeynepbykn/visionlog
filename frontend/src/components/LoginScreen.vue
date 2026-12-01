<script setup>
import { ref } from 'vue'
import { login } from '../services/authApi.js'

const emit = defineEmits(['authenticated'])
const email = ref('')
const password = ref('')
const error = ref('')
const submitting = ref(false)

async function submit() {
  if (submitting.value) return
  submitting.value = true
  error.value = ''
  try {
    emit('authenticated', await login(email.value, password.value))
    password.value = ''
  } catch (cause) {
    error.value = cause.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <main class="login-page">
    <form class="login-card" @submit.prevent="submit">
      <h1>VisionLog</h1>
      <p>Olay inceleme uygulamasına giriş yapın.</p>
      <label for="login-email">E-posta</label>
      <input id="login-email" v-model.trim="email" type="email" autocomplete="username" required />
      <label for="login-password">Parola</label>
      <input id="login-password" v-model="password" type="password" autocomplete="current-password" required />
      <button type="submit" :disabled="submitting">{{ submitting ? 'Giriş yapılıyor…' : 'Giriş yap' }}</button>
      <p v-if="error" role="alert">{{ error }}</p>
    </form>
  </main>
</template>

<style scoped>
.login-page { min-height: 90vh; display: grid; place-items: center; padding: 1rem; }
.login-card { width: min(100%, 24rem); display: grid; gap: .75rem; padding: 1.5rem; border: 1px solid #cbd5e1; border-radius: .75rem; }
.login-card input { padding: .65rem; font: inherit; }
.login-card button { padding: .7rem; font: inherit; cursor: pointer; }
</style>
