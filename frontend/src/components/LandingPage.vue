<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import ZonePreview from './ZonePreview.vue'

const props = defineProps({ loggedIn: Boolean })
const destination = computed(() => props.loggedIn ? '#panel' : '#giris')
const active = ref(0)
const steps = [
  ['Video seçimi', 'Kamera kaydını açın', 'MP4 dosyasını seçin. Yüklemeden önce önizlemede doğru kaydı açtığınızı kontrol edin.'],
  ['Bölge çizimi', 'İzlenecek alanı belirleyin', 'Makinenin çevresini dikdörtgen ya da çokgenle işaretleyin. Bölgeye bir ad verip kaydedin.'],
  ['Kişi takibi', 'Giriş anını yakalayın', 'VisionLog, aynı kişiyi art arda karelerde izler. Bölge içinde kalmaya devam eden kişi için tek olay açar.'],
  ['Olay inceleme', 'Kanıt karesini inceleyin', 'Olayın zamanını ve görüntüsünü kontrol edin. İnceleyici hesabıyla kararı ve notunuzu kaydedin.'],
]
const questions = [
  ['Canlı kamera bağlayabilir miyim?', 'Bu sürüm kayıtlı MP4 videolarıyla çalışır. Her kayıt en fazla 500 MiB olabilir.'],
  ['Sistem bölgeye girişi nasıl belirliyor?', 'Kişiyi çevreleyen kutunun alt kenarının orta noktası izlenir. Bu nokta art arda üç kare boyunca içeride kaldığında olay oluşturulur.'],
  ['Bir olayı kim doğrulayabilir?', 'Yönetici analizi başlatır. İzleyici kayıtları görebilir. Olay inceleyicisi görüntüyü kontrol edip “Doğrulandı” veya “Yanlış Alarm” kararını kaydeder.'],
  ['Videolar nerede tutuluyor?', 'Yüklenen videolar ve kanıt kareleri yerel sunucuda tutulur. Bu prototipte işletme bazında veri ayrımı yoktur. Yalnızca kullanım izniniz olan kayıtları yükleyin.'],
]
onMounted(async () => {
  await nextTick()
  const id = window.location.hash.slice(1)
  if (['ozellikler', 'isleyis', 'sorular'].includes(id)) document.getElementById(id)?.scrollIntoView()
})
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

    <section id="isleyis" class="workflow">
      <div class="wrap">
        <h2>Bir giriş <em>nasıl kayda geçer?</em></h2>
        <div class="steps">
          <div><b>01</b><h3>Kişi tespiti</h3><p>YOLOv8, görüntüdeki kişilerin etrafına birer kutu çizer.</p></div>
          <div><b>02</b><h3>Takip numarası</h3><p>ByteTrack aynı kişiyi kareler arasında eşleştirir. Takip numarası kişinin kimliğini belirtmez.</p></div>
          <div><b>03</b><h3>Sınır kontrolü</h3><p>Kutunun alt kenarının orta noktası, kişinin zemindeki konumunu yaklaşık olarak gösterir.</p></div>
          <div><b>04</b><h3>Kanıt karesi</h3><p>Kişi art arda üç karede içerideyse görüntü ve video zamanı olayla birlikte kaydedilir.</p></div>
        </div>
      </div>
    </section>
    <section id="sorular" class="faq wrap">
      <h2>Sık sorulan sorular</h2>
      <details v-for="[title, text] in questions" :key="title">
        <summary>{{ title }}</summary><p>{{ text }}</p>
      </details>
    </section>
  </main>
  <footer class="site-footer"><div class="wrap">
    <a href="#anasayfa"><img src="/visionlog.svg" alt="VisionLog" width="140"></a>
    <a href="#ozellikler">Özellikler</a><a href="#sorular">Sık sorulanlar</a>
    <a :href="destination">{{ loggedIn ? 'Panele git' : 'Giriş yap' }} →</a>
  </div></footer>
</template>
