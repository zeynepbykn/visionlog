<script setup>
import { onMounted, reactive, ref } from 'vue'
import { addEmployee, changeEmployeeRole, deactivateEmployee, listEmployees } from '../services/teamApi.js'

const roles = {
  event_reviewer: 'Olay inceleyicisi',
  viewer: 'İzleyici',
}

const form = reactive({ name: '', email: '', role: 'viewer', password: '' })
const employees = ref([])
const loading = ref(true)
const loadError = ref('')
const actionError = ref('')
const notice = ref('')
const busy = ref(false)
const pendingDeactivation = ref(null)

async function loadTeam() {
  loading.value = true
  loadError.value = ''
  try {
    employees.value = await listEmployees()
  } catch (error) {
    loadError.value = error.message
  } finally {
    loading.value = false
  }
}

onMounted(loadTeam)

function upsert(employee) {
  const existing = employees.value.findIndex(item => item.id === employee.id)
  if (existing < 0) employees.value = [...employees.value, employee]
  else employees.value[existing] = employee
}

async function createEmployee() {
  if (busy.value || loading.value || loadError.value || !form.name.trim() || !form.email.trim()) return
  busy.value = true
  actionError.value = ''
  notice.value = ''
  try {
    const employee = await addEmployee({ ...form })
    upsert(employee)
    Object.assign(form, { name: '', email: '', role: 'viewer', password: '' })
    notice.value = `${employee.name} ekibe eklendi.`
  } catch (error) {
    actionError.value = error.message
  } finally {
    busy.value = false
  }
}

async function changeRole(employee, event) {
  const role = event.target.value
  event.target.value = employee.role
  if (busy.value || !employee.is_active || role === employee.role) return
  busy.value = true
  notice.value = ''
  actionError.value = ''
  try {
    upsert(await changeEmployeeRole(employee.id, role))
    notice.value = `${employee.name} için rol güncellendi.`
  } catch (error) {
    actionError.value = error.message
  } finally {
    busy.value = false
  }
}

async function closeAccess() {
  const employee = pendingDeactivation.value
  if (!employee || busy.value) return
  busy.value = true
  notice.value = ''
  actionError.value = ''
  try {
    upsert(await deactivateEmployee(employee.id))
    pendingDeactivation.value = null
    notice.value = `${employee.name} için erişim kapatıldı.`
  } catch (error) {
    actionError.value = error.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="team wrap">
    <header class="team-heading">
      <div>
        <h1>Ekip ve Yetkiler</h1>
        <p>İşletmenizdeki çalışanları ekleyin ve olay kayıtlarına erişimlerini yönetin.</p>
      </div>
      <a class="btn outline" href="#panel">Analiz paneline dön</a>
    </header>

    <p v-if="notice" class="feedback" role="status">{{ notice }}</p>
    <p v-if="actionError" class="feedback error" role="alert">{{ actionError }}</p>

    <div class="team-layout">
      <form class="employee-form" @submit.prevent="createEmployee">
        <h2>Çalışan ekle</h2>
        <fieldset :disabled="busy || loading || !!loadError">
          <label for="team-name">Ad soyad</label>
          <input id="team-name" v-model="form.name" autocomplete="off" required maxlength="120" />
          <label for="team-email">E-posta</label>
          <input id="team-email" v-model="form.email" type="email" autocomplete="off" required maxlength="254" />
          <label for="team-role">Rol</label>
          <select id="team-role" v-model="form.role">
            <option v-for="(label, role) in roles" :key="role" :value="role">{{ label }}</option>
          </select>
          <p class="field-help">İnceleyici karar ve not kaydedebilir. İzleyici olayları görüntüleyebilir.</p>
          <label for="team-password">İlk giriş parolası</label>
          <input id="team-password" v-model="form.password" type="password" autocomplete="new-password"
            required minlength="12" maxlength="128" aria-describedby="team-password-help" />
          <p id="team-password-help" class="field-help">
            En az 12 karakter girin. Hesap bilgilerini çalışanla güvenli bir kanaldan paylaşın.
          </p>
          <button class="btn" type="submit">Çalışanı ekle</button>
        </fieldset>
      </form>

      <section class="employee-list" aria-labelledby="team-list-title">
        <h2 id="team-list-title">Çalışanlar</h2>
        <p v-if="loading" role="status">Ekip yükleniyor…</p>
        <div v-else-if="loadError">
          <p role="alert">{{ loadError }}</p>
          <button type="button" @click="loadTeam">Tekrar dene</button>
        </div>
        <p v-else-if="employees.length === 0">Henüz çalışan hesabı yok.</p>
        <ul v-else>
          <li v-for="employee in employees" :key="employee.id">
            <div class="employee-row">
              <div class="employee-identity">
                <strong>{{ employee.name }}</strong>
                <span>{{ employee.email }}</span>
              </div>
              <select v-if="employee.is_active" :value="employee.role"
                :aria-label="`${employee.name} için rol`" :disabled="busy"
                @change="changeRole(employee, $event)">
                <option v-for="(label, role) in roles" :key="role" :value="role">{{ label }}</option>
              </select>
              <span v-else>{{ roles[employee.role] }}</span>
              <button v-if="employee.is_active" class="close-access" type="button" :disabled="busy"
                :aria-label="`${employee.name} erişimini kapat`" @click="pendingDeactivation = employee">
                Erişimi kapat
              </button>
              <span v-else class="inactive">Erişim kapalı</span>
            </div>
            <div v-if="pendingDeactivation?.id === employee.id" class="confirm-access">
              <p>Bu çalışanın açık oturumları kapanacak ve hesap tekrar giriş yapamayacak.</p>
              <button type="button" :disabled="busy" @click="pendingDeactivation = null">Vazgeç</button>
              <button class="close-access" type="button" :disabled="busy" @click="closeAccess">Erişimi kapatmayı onayla</button>
            </div>
          </li>
        </ul>
      </section>
    </div>
  </main>
</template>

<style scoped>
.team { padding-block: 38px 90px; }
.team-heading { display: flex; align-items: start; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 24px; }
.team-heading h1 { font-size: 36px; }
.team-heading p { margin: 8px 0 0; }
.team-layout { display: grid; grid-template-columns: minmax(260px, 1fr) minmax(0, 2fr); gap: 24px; align-items: start; }
.employee-form, .employee-list { border: 1px solid var(--line); border-radius: 8px; padding: clamp(16px, 2vw, 24px); }
.employee-form { background: var(--tint); }
.employee-form fieldset { display: grid; gap: 6px; border: 0; padding: 0; margin: 16px 0 0; min-width: 0; }
.employee-form label { font-weight: 700; margin-top: 8px; }
.employee-form input, .employee-form select { width: 100%; }
.employee-form button { margin-top: 10px; }
.team .field-help { font-size: .9rem; margin: 0; }
.employee-list ul { padding: 0; margin: 12px 0 0; list-style: none; }
.employee-list li { border-top: 1px solid var(--line); padding-block: 14px; }
.employee-row { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; align-items: center; gap: 10px; }
.employee-identity { display: grid; gap: 3px; overflow-wrap: anywhere; }
.employee-identity span, .inactive { font-size: .9rem; color: var(--muted); }
.team .close-access { color: #a3223b; }
.confirm-access, .feedback { background: var(--tint); padding: 12px; border-radius: 6px; }
.confirm-access { margin-top: 12px; }
.confirm-access p { margin-top: 0; }
.confirm-access button { margin: 0 8px 4px 0; }
.feedback.error { color: #a3223b; }
@media (max-width: 900px) {
  .team-layout { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 520px) {
  .employee-row { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
  .employee-identity { grid-column: 1 / -1; }
  .employee-row select, .employee-row button { max-width: 100%; }
}
</style>
