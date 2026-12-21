# VisionLog

VisionLog, kayıtlı kamera görüntülerinde **yasak bölgeye girişleri** bulmaya
yardımcı olan bir iş güvenliği prototipidir. Kullanıcı, videonun tamamını
baştan sona izlemek zorunda kalmadan olası ihlalleri zaman bilgisi ve kanıt
görüntüsüyle inceleyebilir.

## Örnek kullanım

Bir atölyede, çalışan bir makinenin çevresine ayrılan güvenlik alanına
vardiya boyunca kimsenin girip girmediğini kontrol etmek istediğinizi düşünün.

1. **Videoyu yükleyin.** Kullanım izniniz olan MP4 kaydını seçip önizleyin.
2. **Bölgeyi çizin.** Makinenin çevresindeki alanı görüntü üzerinde dikdörtgen
   veya çokgen olarak işaretleyin. Bölgeye ad verip kaydedin.
3. **Analizi başlatın.** VisionLog kişileri kareler boyunca takip eder.
   Aynı kişiyi art arda yeterli sayıda karede bölge içinde gördüğünde bir
   olay oluşturur. Kişi içeride kaldığı sürece her kare için yeni olay açmaz.
4. **Olayları inceleyin.** Listeden bir olay seçerek videodaki zamanını ve
   kanıt görüntüsünü kontrol edin. Olay inceleyicisi, tespiti **Doğrulandı**
   veya **Yanlış Alarm** olarak işaretleyebilir ve not ekleyebilir.

## Bölgeye giriş nasıl belirlenir?

VisionLog, kişinin zemindeki konumunu tahmin etmek için görüntüde kişiyi
çevreleyen kutunun alt kenarının orta noktasını kullanır. Örneğin bir
çalışanın kolu çizginin ötesine uzansa bile bu nokta dışarıda kaldığı
sürece sistem kişiyi bölgenin içinde saymaz.

Kamera açısı veya kişinin başka bir nesnenin arkasında kalması bu tahmini
etkileyebilir. Bu nedenle olay kayıtları insan incelemesine sunulur.

## Prototipin kapsamı

Mevcut sürüm yerel ortamda kayıtlı MP4 videolarını işler. Canlı kamera
bağlantısı ve baret ihlali henüz desteklenmez. Bölge başına yasak giriş
veya kişi kapasitesi kuralıyla analiz yapılabilir.
Video, analiz ve olay kayıtlarına erişim işletme ve kullanıcı rolüne göre
sınırlandırılır. Ekip yönetimi ekranı henüz yoktur.

## Yerel kurulum

Uygulamayı kendi bilgisayarınızda denemek için [Windows kurulum rehberini](docs/setup.md)
izleyin. [Arayüz rehberinde](frontend/README.md) web uygulamasını başlatma
adımlarını bulabilirsiniz.

Görüntü işleme için YOLOv8 ve ByteTrack, web arayüzü için Vue, sunucu ve
veritabanı için FastAPI ve PostgreSQL kullanılır.

## Proje ekibi

Beiza Achmet · Kübra Topcu · Zeynep Baykan · Fuat Efe Özdemir · Sude Özbay
