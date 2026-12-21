# İsterler Raporu — Olay Kuralları, Olay Listesi ve Kanıt İnceleme Bölümü (Fuat Efe Özdemir)

> **Not:** Bu belge, `docs/requirements-draft.md` içine birleştirilmek üzere hazırlanmıştır. Bölüm numaraları (`4.X`, `4.Y`, `4.Z`) birleştirme sırasında ana rapor sırasına göre güncellenecektir. Baret ve kapasite kuralları hedeflenen ürün kapsamındadır; mevcut prototipte yalnızca yasak bölge (`restricted_entry`) kuralı ilk bütünleşik akış olarak geliştirilmektedir.

---

## Bölüm 4. Sistem Özellikleri (Fonksiyonel İsterler)

### 4.X Güvenlik Kuralı Tanımlama ve Zamansal Olay Tespiti (UC-8)

- **Açıklama:** İşletme Yöneticisi, tanımlı bir bölge için güvenlik kuralı (yasak bölgeye giriş, baret kullanımı veya kişi kapasitesi) ve zamansal doğrulama parametrelerini belirler. Analiz sırasında sistem, ardışık karelerden gelen bölge durumlarını değerlendirerek tekrar etmeyen olay kayıtları üretir.
- **Öncelik:** Yüksek

#### Uyarı / Yanıt Dizileri
**Temel Akış (Yasak Bölge Kuralı ve Olay Üretimi):**
1. İşletme Yöneticisi, tanımlı bir bölgeyi seçerek kural türünü (`restricted_entry`) ve minimum ardışık süre/kare eşiğini girer.
2. Sistem, parametreleri doğrular ve kuralı ilgili bölgeye bağlayarak kaydeder.
3. Analiz çalıştırıldığında sistem, her karedeki `track_states` verisini video zamanına (`timestamp_s`) göre değerlendirir.
4. Aynı `track_id` değerine sahip bir kişi belirlenen ardışık eşik boyunca bölge içinde kaldığında sistem tek bir `restricted_entry` olayı başlatır (`started_at_s` ve `evidence_timestamp_s` atanır, `ended_at_s` değeri `null` kalır).
5. Kişi bölgeden çıktığında veya takip kaybı tolerans süresi dolduğunda sistem olayın bitiş zamanını (`ended_at_s`) güncelleyerek olayı kapatır.

**Alternatif Akışlar:**
- **A1 (Kısa süreli yanlış tespit):** Kişi, belirlenen minimum ardışık eşik dolmadan bölgeden çıkarsa sistem olay kaydı oluşturmaz.
- **A2 (Geçici takip kaybı):** Aktif bir olay sırasında `track_id` takip kaybı nedeniyle bir veya daha fazla karede görünmezse, sistem tanımlı tolerans süresi dolana kadar olayı kapatmaz; aynı `track_id` tolerans süresi içinde bölgede yeniden görünürse yeni olay açmadan mevcut olayı sürdürür.
- **A3 (Kimliksiz tespit):** `track_id` değeri `null` olan tespitler, kişi bazlı süreklilik olayına (`restricted_entry`) dahil edilmez; yalnızca anlık bölge kişi sayımında (`person_count`) kullanılır.
- **A4 (Geçersiz kural parametresi):** Yönetici, eşik değeri olarak sıfır veya negatif bir sayı girerse sistem kaydı reddeder ve geçerli değer aralığını gösteren hata mesajı gösterir.

#### Fonksiyonel İsterler
- **FR-8.1:** Sistem, İşletme Yöneticisinin tanımlı bir bölgeye `restricted_entry`, baret veya kapasite türlerinden bir güvenlik kuralı bağlamasına izin vermelidir.
- **FR-8.2:** Sistem, her güvenlik kuralı için minimum ardışık ihlal eşiği ve takip kaybı tolerans süresinin pozitif sayısal değer olarak tanımlanmasını zorunlu kılmalıdır.
- **FR-8.3:** Sistem, aynı `analysis_id`, `zone_id` ve `track_id` için devam eden bir `restricted_entry` olayı varken takip eden karelerde yeni bir olay kaydı oluşturmamalıdır.
- **FR-8.4:** Sistem, oluşturulan her `restricted_entry` olayında `analysis_id`, `organization_id`, `video_id`, `zone_id`, `track_id`, `event_type`, `started_at_s`, `ended_at_s` ve `evidence_timestamp_s` alanlarını eksiksiz kaydetmelidir.
- **FR-8.5:** Sistem, olay zamanlarını bilgisayarın sistem saatine göre değil, videonun başlangıcından itibaren geçen saniye (`timestamp_s`) değerine göre hesaplamalıdır.
- **FR-8.6:** Sistem, `track_id` değeri `null` olan kişi tespitlerini kişi bazlı süreklilik olaylarına dahil etmemelidir.
- **FR-8.7:** Sistem, baret kuralında `helmet_status` değeri `unknown` olan tespitleri kesin baretsiz (`no_helmet`) ihlali olarak kaydetmemelidir.

---

### 4.Y Aktif Uyarıları ve Olay Listesini Görüntüleme (UC-11)

- **Açıklama:** Olay İnceleyicisi ve İzleyici rolleri, tamamlanan veya sürmekte olan bir analize ait tespit edilen güvenlik olaylarını liste halinde görüntüler ve filtreler.
- **Öncelik:** Yüksek

#### Uyarı / Yanıt Dizileri
**Temel Akış:**
1. Kullanıcı, analiz detay veya olaylar ekranını açar.
2. Arayüz, `GET /api/analyses/{analysis_id}/events` uç noktasından yalnızca kullanıcının yetkili olduğu işletmeye ait olay listesini ister.
3. Sistem, olayları başlangıç zamanına (`started_at_s`) göre sıralı biçimde; olay türü, bölge adı, başlangıç/bitiş zamanı ve durum bilgisiyle listeler.

**Alternatif Akışlar:**
- **A1 (Boş olay listesi):** Analiz sonucunda herhangi bir ihlal tespit edilmediyse arayüz "Bu analizde kayıtlı olay bulunmamaktadır" mesajını gösterir.
- **A2 (Yetkisiz erişim):** Kullanıcı kendi işletmesine ait olmayan bir `analysis_id` ile sorgu yaparsa sistem `HTTP 403` döndürür ve arayüz erişim reddi mesajı gösterir.
- **A3 (API bağlantı hatası):** Sunucuya erişilemezse arayüz kullanıcıya yeniden deneme seçeneği sunan açık bir hata mesajı gösterir.

#### Fonksiyonel İsterler
- **FR-11.1:** Sistem, yetkili kullanıcının bir analize ait olayları `started_at_s`, `ended_at_s`, `event_type` ve `zone_id` bilgileriyle listelemesini sağlamalıdır.
- **FR-11.2:** Sistem, olay listesi yanıtlarında sunucu içindeki fiziksel dosya yollarını (`file_path`, `preview_path`, `evidence_path`) istemciye döndürmemelidir.
- **FR-11.3:** Sistem, `ended_at_s` değeri `null` olan olayları arayüzde "Devam Ediyor" etiketiyle göstermelidir.
- **FR-11.4:** Sistem, kullanıcının yalnızca kendi `organization_id` kapsamındaki analizlere ait olayları görüntülemesine izin vermelidir.

---

### 4.Z Olayı ve Kanıt Görüntüsünü Değerlendirme (UC-12)

- **Açıklama:** Olay İnceleyicisi, listeden seçtiği bir olayın detaylarını ve kanıt görüntüsünü inceler; olayın gerçek bir ihlal mi yoksa yanlış alarm mı olduğunu işaretleyerek kararını kaydeder.
- **Öncelik:** Yüksek

#### Uyarı / Yanıt Dizileri
**Temel Akış:**
1. Olay İnceleyicisi, olay listesinden bir kayda tıklar.
2. Arayüz, olayın ayrıntılarını gösterir ve `GET /api/events/{event_id}/evidence` adresinden kanıt görüntüsünü yükler.
3. Olay İnceleyicisi görüntüyü inceleyerek olayı "Doğrulandı" veya "Yanlış Alarm" olarak işaretler ve isteğe bağlı inceleme notu ekler.
4. Sistem, değerlendirme kararını, inceleyen kullanıcıyı ve zaman damgasını veritabanına kaydeder.

**Alternatif Akışlar:**
- **A1 (Kanıt görüntüsü bulunamaması):** Kanıt dosyası silinmiş veya üretilememişse sunucu `HTTP 404` döndürür; arayüz kırık görsel yerine "Kanıt görüntüsü bulunamadı" uyarısı gösterir.
- **A2 (Yetkisiz değerlendirme):** İzleyici rolündeki kullanıcı değerlendirme durumunu değiştirmeye çalışırsa sistem değişikliği reddeder (`HTTP 403`) ve değerlendirme düğmelerini devre dışı bırakır.

#### Fonksiyonel İsterler
- **FR-12.1:** Sistem, seçilen olayın kanıt görüntüsünü doğrudan dosya yolu yerine yetki kontrollü `GET /api/events/{event_id}/evidence` uç noktası üzerinden sunmalıdır.
- **FR-12.2:** Sistem, Olay İnceleyicisinin bir olayı "Doğrulandı" veya "Yanlış Alarm" olarak işaretlemesine olanak tanımalıdır.
- **FR-12.3:** Sistem, İzleyici rolündeki kullanıcıların olay değerlendirme durumunu değiştirmesini engellemelidir.
- **FR-12.4:** Sistem, arayüzdeki olay uyarılarını yalnızca renk koduyla değil, metin etiketiyle de göstermeli ve klavye ile gezinmeyi desteklemelidir.

---

## İzlenebilirlik Tablosu (Fuat Bölümü)

| Kullanım Senaryosu | İlgili Aktör(ler) | Karşılayan Fonksiyonel İsterler |
| --- | --- | --- |
| UC-8: Güvenlik Kuralı Tanımla | İşletme Yöneticisi | FR-8.1, FR-8.2, FR-8.3, FR-8.4, FR-8.5, FR-8.6, FR-8.7 |
| UC-11: Aktif Uyarıları Görüntüle | Olay İnceleyicisi, İzleyici | FR-11.1, FR-11.2, FR-11.3, FR-11.4 |
| UC-12: Olayı Değerlendir | Olay İnceleyicisi | FR-12.1, FR-12.2, FR-12.3, FR-12.4 |

---

## Bölüm 3 ve Bölüm 5 İçin Ek Girdiler

### 3.1 Kullanıcı Arayüzü Taslak Kuralları (Olay Listesi ve Kanıt İnceleme)
- **Olay Listesi Ekranı:** Üstte analiz seçimi ve olay türü filtresi; ortada `Olay Türü | Bölge | Başlangıç (sn) | Bitiş (sn) | Durum | İncele` sütunlarını içeren tablo.
- **Kanıt İnceleme Paneli/Ekranı:** Sol/üst alanda kanıt görüntüsü (`evidence_timestamp_s` bilgisiyle), sağ/alt alanda olay üstverileri (`zone_id`, `track_id`, süre) ve yalnızca Olay İnceleyicisine aktif olan `Doğrulandı` / `Yanlış Alarm` düğmeleri.

### 5.1 Performans ve Kalite Hedefleri (Fizibilite Tablo 15 ile Tutarlı)
- **Olay Yakalama Doğruluğu:** Test kayıtlarında önceden işaretlenmiş en az 10 yasak bölge ihlalinin en az 8'i (%80) sistem tarafından yakalanmalıdır.
- **Yanlış Alarm Sınırı:** İhlal içermeyen 10 dakikalık test videosunda sistem en fazla 2 yanlış olay üretmelidir.

### 5.4 İş Kuralları
- **BR-1 (Tekrar Önleme):** Aynı kişinin aynı yasak bölgedeki kesintisiz ihlali, süresi boyunca yalnızca tek bir olay kaydı olarak tutulur.
- **BR-2 (İnsan Onayı ve Etik Sınır):** Sistemin ürettiği olaylar karar destek amaçlıdır; bir görevli tarafından doğrulanmadan otomatik disiplin işlemi veya çalışan performans puanlaması için kullanılamaz.
