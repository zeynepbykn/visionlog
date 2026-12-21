<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import ZonePreview from './ZonePreview.vue'

const props = defineProps({ loggedIn: Boolean, accountHome: { type: String, default: '#panel' } })
const destination = computed(() => props.loggedIn ? props.accountHome : '#giris')
const active = ref(0)
const steps = [
  ['Video seçimi', 'Kamera kaydını açın', 'MP4 dosyasını seçin. Yüklemeden önce önizlemede doğru kaydı açtığınızı kontrol edin.'],
  ['Bölge çizimi', 'İzlenecek alanı belirleyin', 'Makinenin çevresini dikdörtgen ya da çokgenle işaretleyin. Bölgeye bir ad verip kaydedin.'],
  ['Kişi takibi', 'Giriş anını yakalayın', 'VisionLog, aynı kişiyi art arda karelerde izler. Bölge içinde kalmaya devam eden kişi için tek olay açar.'],
  ['Olay inceleme', 'Kanıt karesini inceleyin', 'Olayın zamanını ve görüntüsünü kontrol edin. İnceleyici hesabıyla kararı ve notunuzu kaydedin.'],
]
const workflow = [
  { title: 'Kişileri takip edin', text: 'YOLOv8 kişileri bulur. ByteTrack aynı kişiyi kareler boyunca bir takip numarasıyla izler.', scene: 2 },
  { title: 'Bölge sınırını kontrol edin', text: 'Kişi kutusunun alt kenarının orta noktası, zemindeki yaklaşık konumu gösterir.', scene: 1 },
  { title: 'Giriş anını kaydedin', text: 'Kişi bölgeye kaydedilen ardışık kare eşiğine ulaştığında VisionLog bir olay açar. İnceleyici kanıt karesini ve video zamanını kontrol eder.', scene: 3 },
]
const workflowIndex = ref(0)
let observer

function selectWorkflow(index) {
  workflowIndex.value = index
}

function showExample(index) {
  active.value = index
}

const questions = [
  ['Canlı kamera bağlayabilir miyim?', 'Bu sürüm kayıtlı MP4 videolarıyla çalışır. Her kayıt en fazla 500 MiB olabilir.'],
  ['Sistem bölgeye girişi nasıl belirliyor?', 'Kişiyi çevreleyen kutunun alt kenarının orta noktası izlenir. Bu nokta bölgeye kaydedilen kare eşiği kadar art arda içeride kaldığında olay oluşturulur.'],
  ['Bir olayı kim doğrulayabilir?', 'Yönetici analizi başlatır. İzleyici kayıtları görebilir. Olay inceleyicisi görüntüyü kontrol edip “Doğrulandı” veya “Yanlış Alarm” kararını kaydeder.'],
  ['Videolar nerede tutuluyor?', 'Yüklenen videolar ve kanıt kareleri yerel sunucuda tutulur. Kayıtlara yalnızca ilgili işletmenin yetkili kullanıcıları erişebilir. Yalnızca kullanım izniniz olan kayıtları yükleyin.'],
]
onMounted(async () => {
  await nextTick()
  if ('IntersectionObserver' in window) {
    observer = new IntersectionObserver(entries => {
      const visible = entries.find(entry => entry.isIntersecting)
      if (visible) selectWorkflow(Number(visible.target.dataset.workflowIndex))
    }, { rootMargin: '-34% 0px -42% 0px' })
    document.querySelectorAll('[data-workflow-index]').forEach(item => observer.observe(item))
  }
  const id = window.location.hash.slice(1)
  if (['ozellikler', 'isleyis', 'araclar', 'sorular'].includes(id)) document.getElementById(id)?.scrollIntoView()
})
onBeforeUnmount(() => observer?.disconnect())
</script>

<template>
  <main class="home">
    <section class="hero wrap">
      <h1>Kamera kayıtlarında<br><em>yasak bölge ihlallerini</em> bulun</h1>
      <p>VisionLog ile videoda bir alan çizin. Bölgeye giriş anlarını<br class="wide"> tüm kaydı izlemeden kanıt kareleriyle inceleyin.</p>
      <div class="actions">
        <a class="btn" :href="destination">{{ loggedIn ? 'Panele git' : 'Başlayın' }}</a>
        <a class="btn outline" href="#ozellikler">Örneği incele</a>
      </div>
    </section>

    <section id="ozellikler" class="wrap" aria-label="Özellikler">
      <div class="showcase">
        <div class="tabs">
          <button v-for="(step, i) in steps" :key="step[0]" :aria-pressed="i === active"
            @click="active = i">{{ step[0] }}</button>
        </div>
        <div class="showcase-body">
          <div aria-live="polite">
            <h2>{{ steps[active][1] }}</h2>
            <p>{{ steps[active][2] }}</p>
            <button class="btn" @click="active = (active + 1) % steps.length">
              {{ active === 3 ? 'Başa dön' : 'Sonraki adım' }} →
            </button>
          </div>
          <ZonePreview :step="active" />
        </div>
      </div>
    </section>

    <section id="isleyis" class="workflow" aria-labelledby="workflow-title">
      <div class="wrap">
        <h2 id="workflow-title">Bir giriş <em>nasıl kayda geçer?</em></h2>
        <div class="workflow-grid">
          <div class="workflow-scenes" aria-hidden="true">
            <ZonePreview :step="workflow[workflowIndex].scene" />
            <p>{{ workflow[workflowIndex].title }}</p>
          </div>
          <ol class="workflow-steps">
            <li v-for="(item, index) in workflow" :key="item.title"
              :data-workflow-index="index" :class="{ 'is-current': index === workflowIndex }">
              <h3>
                <button type="button" :aria-pressed="index === workflowIndex" @click="selectWorkflow(index)">
                  {{ item.title }}
                </button>
                <span class="workflow-mobile-title">{{ item.title }}</span>
              </h3>
              <p>{{ item.text }}</p>
              <div class="workflow-mobile-scene">
                <ZonePreview :step="item.scene" compact />
              </div>
            </li>
          </ol>
        </div>
      </div>
    </section>

    <section id="araclar" class="wrap feature-section" aria-labelledby="features-title">
      <h2 id="features-title">Bölge çizimi ve kanıt inceleme</h2>
      <div class="feature-grid">
        <article class="feature-card">
          <ZonePreview :step="1" compact />
          <div class="feature-copy">
            <h3>Sınırı görüntü üzerinde çizin</h3>
            <p>Dikdörtgen veya çokgen çizerek yalnızca izlemek istediğiniz alanı seçin.</p>
            <a href="#ozellikler" @click="showExample(1)">Bölge çizimi örneği <span aria-hidden="true">→</span></a>
          </div>
        </article>
        <article class="feature-card">
          <ZonePreview :step="3" compact />
          <div class="feature-copy">
            <h3>Kanıt karesini inceleyin</h3>
            <p>İlgili kareyi açın, giriş zamanını kontrol edin ve değerlendirme ekleyin.</p>
            <a href="#ozellikler" @click="showExample(3)">Olay inceleme örneği <span aria-hidden="true">→</span></a>
          </div>
        </article>
      </div>
    </section>
    <section id="sorular" class="faq wrap">
      <h2>Sık sorulan sorular</h2>
      <details v-for="[title, text] in questions" :key="title">
        <summary>{{ title }}</summary><p>{{ text }}</p>
      </details>
    </section>
  </main>
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div class="footer-brand">
        <a href="#anasayfa"><img src="/visionlog.svg" alt="VisionLog" width="140"></a>
        <p>Kamera kayıtlarından bölge ihlali tespiti ve kanıt inceleme.</p>
      </div>
      <nav aria-label="Ürün bağlantıları">
        <h2>Ürün</h2>
        <a href="#ozellikler">Etkileşimli örnek</a>
        <a href="#araclar">Bölge ve olay araçları</a>
        <a :href="destination">{{ loggedIn ? 'Panele git' : 'Giriş yap' }}</a>
      </nav>
      <nav aria-label="Proje ve kaynak bağlantıları">
        <h2>Proje ve kaynaklar</h2>
        <a href="#isleyis">Nasıl çalışır?</a>
        <a href="#sorular">Sık sorulan sorular</a>
      </nav>
    </div>
  </footer>
</template>
