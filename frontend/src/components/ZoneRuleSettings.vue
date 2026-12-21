<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { getZoneRuleSettings, updateZoneRuleSettings } from '../services/api.js'
import { ruleLabels } from '../utils/ruleLabels.js'

const props = defineProps({
  videoId: { type: Number, required: true },
  zoneId: { type: Number, required: true },
  ruleType: { type: String, required: true },
  disabled: Boolean,
})

const restrictedEntryFields = [
  { key: 'min_consecutive_frames', label: 'Ardışık kare sayısı', min: 1, step: '1',
    help: 'Olay açılmadan önce kişi bölgede kaç kare üst üste görünmeli?' },
  { key: 'missing_timeout_s', label: 'Takip kaybı toleransı (sn)', min: 0, step: 'any',
    help: 'Kişi karede kaybolduğunda olay kapatılmadan önce ne kadar beklenecek?' },
  { key: 'min_outside_s', label: 'Bölge dışında bekleme (sn)', min: 0, step: 'any',
    help: 'Kişi bölge dışında ne kadar kalırsa olay kapatılacak?' },
]

const capacityFields = [
  { key: 'max_people', label: 'Kişi sınırı', min: 0, step: '1',
    help: 'Bölgede aynı anda bulunabilecek en fazla kişi sayısı.' },
  { key: 'min_consecutive_frames', label: 'Ardışık kare sayısı', min: 1, step: '1',
    help: 'Olay açılmadan önce sınır kaç kare üst üste aşılmalı?' },
]
const fields = computed(() => props.ruleType === 'capacity_exceeded' ? capacityFields : restrictedEntryFields)
const draft = reactive({ min_consecutive_frames: 3, max_people: '' })
const loaded = ref(false)
const saved = ref(null)
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const notice = ref('')
const dirty = computed(() => loaded.value && (saved.value === null || fields.value.some(({ key }) => draft[key] !== saved.value[key])))
const valid = computed(() => fields.value.every(({ key, min, step }) => {
  const value = draft[key]
  return Number.isFinite(value) && value >= min && (step !== '1' || Number.isSafeInteger(value))
}))
const ready = computed(() => saved.value !== null && valid.value && !dirty.value && !loading.value && !saving.value)

function setSaved(settings) {
  saved.value = settings
  Object.assign(draft, settings)
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    const settings = await getZoneRuleSettings(props.videoId, props.zoneId, props.ruleType)
    if (settings !== null) setSaved(settings)
    loaded.value = true
  } catch (cause) {
    error.value = cause.message
  } finally {
    loading.value = false
  }
}

async function save() {
  if (!dirty.value || !valid.value || saving.value || props.disabled) return
  saving.value = true
  error.value = ''
  notice.value = ''
  try {
    const settings = Object.fromEntries(fields.value.map(({ key }) => [key, draft[key]]))
    setSaved(await updateZoneRuleSettings(props.videoId, props.zoneId, props.ruleType, settings))
    notice.value = 'Eşikler kaydedildi. Yeni analizler bu değerleri kullanacak.'
  } catch (cause) {
    error.value = cause.message
  } finally {
    saving.value = false
  }
}

onMounted(load)
defineExpose({ ready })
</script>

<template>
  <div class="rule-settings">
    <h3>{{ ruleLabels[ruleType] }}</h3>
    <p>Bu bölgenin eşikleri analiz başlatıldığında sabitlenir.</p>
    <p v-if="loading" role="status">Eşikler yükleniyor…</p>
    <form v-else-if="loaded" @submit.prevent="save">
      <fieldset :disabled="saving || disabled">
        <div v-for="field in fields" :key="field.key" class="rule-field">
          <label :for="'rule-' + field.key">{{ field.label }}</label>
          <input :id="'rule-' + field.key" v-model.number="draft[field.key]"
            type="number" :min="field.min" :step="field.step" required
            :aria-describedby="'rule-help-' + field.key" @input="notice = ''" />
          <small :id="'rule-help-' + field.key">{{ field.help }}</small>
        </div>
      </fieldset>
      <button type="submit" :disabled="!dirty || !valid || saving || disabled">
        {{ saving ? 'Kaydediliyor…' : 'Eşikleri kaydet' }}
      </button>
      <button v-if="dirty && saved" class="btn outline" type="button" :disabled="saving || disabled"
        @click="setSaved(saved); error = ''">Değişikliği geri al</button>
      <p v-if="dirty && !saving">Analizi başlatmadan önce değişiklikleri kaydedin.</p>
    </form>
    <p v-if="notice" role="status">{{ notice }}</p>
    <p v-if="error" role="alert">{{ error }}</p>
    <button v-if="error && !loaded && !loading" type="button" @click="load">Tekrar dene</button>
  </div>
</template>

<style scoped>
.rule-settings { padding: 16px; margin: 12px 0 20px; border: 1px solid var(--line); border-radius: 6px; background: white; }
.rule-settings form { display: block; margin: 12px 0 0; }
.rule-settings fieldset { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; min-width: 0; border: 0; padding: 0; margin: 0 0 12px; }
.rule-field { display: flex; flex-direction: column; gap: 6px; }
.rule-field label { font-weight: 700; }
.rule-field input { width: 100%; }
.rule-field small { color: var(--muted); }
.rule-settings button + button { margin-left: 8px; }
@media (max-width: 720px) {
  .rule-settings fieldset { grid-template-columns: minmax(0, 1fr); }
}
</style>
