# Entegrasyon sözleşmesi

Bu belge, VisionLog ders prototipinin modülleri arasında kullanılacak **hedef veri
biçimini** tanımlar. Alan adlarını değiştiren üye, ilgili modül sahipleriyle anlaşır;
aynı değişiklikte kodu, örneği ve bu belgeyi günceller. Aşağıdaki örneklerin
tamamı bugün çalışan uçtan uca sistem anlamına gelmez. Güncel uygulama farkları
en alttaki tabloda gösterilmiştir.

İlk bütünleşik akış: izinli MP4 → kişi tespiti/takibi → bölge hesabı → zamansal
olay kuralı → olay ve kanıt kaydı → web arayüzünde inceleme. Baret ve kapasite
kuralları proje kapsamında kalır; ilk bütünleşik deneme yasak bölge olayıdır.

## Genel kurallar

- `timestamp_s` ve `*_at_s`: videonun başlangıcından itibaren saniye;
  bilgisayarın işlem süresi veya takvim zamanı değil.
- Koordinatlar: x/y için [0, 1] normalize değerler; başlangıç sol üst.
- Kişi kutusu: `bbox_xyxy = [sol, üst, sağ, alt]`, normalize; sol < sağ,
  üst < alt. Video karesindeki piksel koordinatları bu biçime dönüştürülür.
- Bölge: `points = [[x, y], ...]`, çizim sırasına göre en az üç farklı köşe.
  İlk köşe sona yeniden eklenmez; son ve ilk köşe hesapta bağlanır.
- Bölge çokgeni kendi kendini kesmez; sınırdaki kişi noktası içeride sayılır.
- Kişinin bölge noktası, normalize kutusunun alt orta noktasıdır.
- Ders prototipinde aynı anda tek analiz çalışması hedeflenir; ikinci başlatma
  isteği HTTP 409 ile reddedilir. Kodla doğrulanana kadar tamamlanmış sayılmaz.
- API, işletmeyi oturumdaki kullanıcıdan alır. Bölgeler ve analizler videonun
  işletmesine bağlıdır. Olay ve kanıt erişimi de aynı işletmeyle sınırlıdır.
  Platform yöneticisi işletme kaynaklarına erişemez.

## Takip → bölge hesabı: hedef kare verisi

```json
{
  "analysis_id": 12,
  "frame_index": 125,
  "timestamp_s": 5.0,
  "tracks": [
    {"track_id": 4, "bbox_xyxy": [0.2, 0.1, 0.4, 0.8], "helmet_status": "unknown"}
  ]
}
```

`frame_index` sıfırdan başlayan kare numarasıdır. `analysis_id` veritabanındaki
analiz kimliğidir; `track_id` yalnızca o analiz içinde anlamlıdır. Kararlı takip
kimliği yoksa `track_id` değeri `null` olur; `-1` birden fazla kişiye aynı kimlik
olarak verilmez. Kimliği olmayan kişi kutusu bölgedeki anlık sayıya katılabilir,
ancak kişi bazlı süreklilik olayında aynı kişiymiş gibi kullanılamaz.

`helmet_status`: `helmet` / `no_helmet` / `unknown`. Baret tespit edilmemesi
tek başına `no_helmet` değildir; model çalışmadığında veya sonuç belirsizse
`unknown` kullanılır. Baret modelinin çıktısı hazır değilken bu alan `unknown`
olur. Takip kaybı kişinin kesin çıktığı veya ihlalin bittiği anlamına gelmez.

## Bölge hesabı → olay kuralları: hedef kare sonucu

```json
{
  "analysis_id": 12,
  "frame_index": 125,
  "timestamp_s": 5.0,
  "zone_id": 7,
  "track_states": [{"track_id": 4, "in_zone": true}],
  "person_count": 1
}
```

Zeynep'in dalındaki `person_in_polygon(bbox_xyxy, points)` tek kişinin `in_zone`
sonucunu, `count_people_in_polygon` ise anlık sayıyı hesaplar. Video analizinde
`prepare_polygon(points)` bölgeyi analiz başında bir kez doğrular;
`build_zone_frame_result(frame_data, zone_id, prepared_polygon)` aynı hazırlanmış
bölgeyi her karede kullanarak yukarıdaki `track_states` ve `person_count` sonucunu
üretir. `frame_data` bu belgedeki kare biçiminde olmalıdır. Kübra'nın
`integration/first-flow` dalındaki `process_video_frame` çıktısı bu alan adlarını
kullanır; iki işlev gerçek kare akışında henüz birbirine bağlanmamıştır.
Kimliği `null` olan kişi anlık sayıya katılır, kimliği `null` olarak korunur.

```python
prepared_polygon = prepare_polygon(points)  # Analiz başında bir kez.
result = build_zone_frame_result(frame_data, zone_id, prepared_polygon)  # Her karede.
```

`feat/first-flow-wiring` dalındaki `process_video_zones`, Kübra'nın
`analyze_video` geri çağrısını bu bölge hesabına ve Fuat'ın `EventEngine`
işlevine bağlar. Başlayan ve kapanan olayları `EventSink` aynı veritabanı satırına
yazar; ayrı worker `queued` işleri alıp durumlarını günceller. Yerel PostgreSQL
ve izinli kişi içeren MP4 ile olay açma/kapatma ve kanıt sunumu doğrulandı.
`person_count` o karede bölge
içinde veya sınırında olan kutuların sayısıdır; zamansal olay kararı değildir.

## Olay motoru → kayıt: hedef olay verisi
İlk olay türü `restricted_entry` olur. Hedef olay verisinde `analysis_id`,
`organization_id`, `video_id`, `zone_id`, `track_id`, `event_type`,
`started_at_s`, `ended_at_s` (devam ediyorsa `null`), `evidence_timestamp_s`
ve sunucu içindeki `evidence_path` bulunur. Geliştirme aşamasındaki geçici
işletme kimliği kullanıcı yetkilendirmesi yerine geçmez.
Yeni olayların `metadata.detections` alanı yalnızca kanıt karesindeki
`track_id`, normalize `bbox_xyxy` ve `in_zone` değerlerini taşır. Kanıt ekranı
bu verilerden kutuları çizer; bütün video kareleri depolanmaz. `in_zone=false`,
kişinin yalnızca ilgili çizilmiş bölgenin dışında olduğunu belirtir.
Kapasite olayı bölge düzeyinde olduğundan `track_id` boş olabilir. İşletme
ilişkisi olayın kaydından inceleme ekranına kadar korunmalıdır.

Devam eden aynı ihlal her karede yeniden kaydedilmez. Kişi 0,5 saniyeden kısa
süre bölge dışında görünürse mevcut olay açık tutulur; daha uzun ayrılık yeni
girişte ayrı olay oluşturabilir. İstemciye sunucu dosya
yolu (`file_path`, `preview_path`, `evidence_path`) verilmez; video ve kanıta
erişim kimlik veya kontrollü URL üzerinden sağlanır. Erişim yetkisi uygulanmadan
gerçek fabrika görüntüleri bu API'ye yüklenmez.

## Planlanan çekirdek HTTP servisleri

Bu liste ilk prototip akışı içindir; öneri raporundaki bütün kullanım
senaryolarının uygulanmış API listesi değildir.

| İşlem | Adres | Girdi / çıktı özeti |
| --- | --- | --- |
| Video yükle | `POST /api/videos` | `multipart/form-data` içinde `file` (MP4); yanıtta `id`, `filename`, `status` |
| Video bilgisi | `GET /api/videos/{video_id}` | Video kimliğiyle durum ve güvenli önizleme bilgisi |
| Kayıtlı MP4 | `GET /api/videos/{video_id}/content` | İşletme yöneticisi kendi videosunu oynatabilir. Zaman atlama için HTTP aralık istekleri desteklenir. |
| Önizleme | `GET /api/videos/{video_id}/preview` | Hazırsa görsel; hazır değilse açık hata |
| Bölge kaydet | `POST /api/videos/{video_id}/zones` | JSON: `name`, `points`; yanıtta `id`, `video_id`, `name`, `points` |
| Bölgeleri listele | `GET /api/videos/{video_id}/zones` | Videoya bağlı bölge listesi |
| Yasak giriş eşikleri | `GET /api/videos/{video_id}/zones/{zone_id}/restricted-entry` ve `PUT /api/videos/{video_id}/zones/{zone_id}/restricted-entry` | İşletme yöneticisi ardışık kare sayısını, takip kaybı toleransını ve bölge dışında bekleme süresini ayarlar. |
| Kapasite eşikleri | `GET` ve `PUT /api/videos/{video_id}/zones/{zone_id}/capacity` | Kişi sınırı ve ardışık kare eşiği. Kapasite ayarı yapılmamış bölge için GET yanıtı `null`. |
| Analiz başlat | `POST /api/analyses` | JSON: `video_id`, `zone_id` ve isteğe bağlı `rule_type` (`restricted_entry` veya `capacity_exceeded`); yalnızca seçilen bölge işlenir. Eşikler analiz kaydına kopyalanır. |
| Aktif analiz | `GET /api/analyses/active` | Yöneticinin işletmesindeki etkin analiz ve video adı |
| Analiz durdur | `POST /api/analyses/{analysis_id}/cancel` | Sıradaki analizi durdurur veya çalışan analiz için durdurma isteği kaydeder. Olay ve kanıt kayıtları korunur. |
| İşletme özeti | `GET /api/overview` | İşletme yöneticisine işletme adı, inceleme bekleyen olay sayısı ve listesi ile son sonuçlanan analizleri döndürür. Aktif iş ayrı uçtan takip edilir. |
| Durum sorgula | `GET /api/analyses/{analysis_id}` | Analizin güncel durumu |
| Olayları listele | `GET /api/analyses/{analysis_id}/events` | Analize ait olaylar |
| Analizli video kareleri | `GET /api/analyses/{analysis_id}/frames` | Video zamanına bağlı kişi kutuları ve bölge durumu; analiz sonrası tekrar oynatma |
| Kanıtı aç | `GET /api/events/{event_id}/evidence` | Yetki kontrolünden sonra kanıt görüntüsü |
| Olayı değerlendir | `PUT /api/events/{event_id}/review` | `decision` (`confirmed` / `false_positive`) ve `note`; yalnızca Olay İnceleyicisi rolü gerekir, değerlendiren kullanıcının kimliği olay kaydında henüz tutulmaz |

Yerel prototipte `POST /api/auth/login`, `GET /api/auth/me` ve
`POST /api/auth/logout` giriş akışını sağlar. API, kullanıcı oturumunu
HttpOnly çerez ve veritabanındaki oturum kaydı ile doğrular. İzleyici yalnızca
görüntüleyebilir; İşletme/Platform Yöneticisi video, bölge ve analiz oluşturabilir;
Yalnızca Olay İnceleyicisi olay değerlendirebilir. İşletme bazında veri
ayrımı henüz uygulanmadığı için gerçek kurum verileriyle çok işletmeli kullanım
bu sürümün kapsamında değildir.

Örnek bölge oluşturma gövdesi:

```json
{"name": "Yasak alan", "points": [[0.2, 0.2], [0.8, 0.2], [0.8, 0.8], [0.2, 0.8]]}
```

Zeynep'in dalındaki Vue bileşeni `VideoZoneSetup.vue`, `video-selected` olayında
seçilen tarayıcı `File` nesnesini; `zone-updated` olayında normalize `points`
dizisini üst bileşene iletir. Bileşenin ayrı düğmeleri seçilen `File` nesnesini
`POST /api/videos` isteğindeki `file` alanına, bölge adı ve `points` dizisini ise
yükleme yanıtındaki video kimliğiyle `POST /api/videos/{video_id}/zones` isteğine
gönderir. İstek kodu ve API entegrasyon dalında birlikte çalışır; izinli MP4 ile
yükleme, bölge kaydı, analiz ve olay kanıtı yerel veritabanında doğrulanmıştır.

İş durumları: `queued` / `running` / `completed` / `failed` / `cancelled`.
Başlatma isteği işi oluşturup döner; HTTP isteği içinde tüm video işlenmez.
Frontend başlangıçta durum sorgulaması kullanır; WebSocket zorunlu değildir.
Dosya türü/boyutu, geçersiz bölge, bulunmayan kimlik ve yetkisiz erişim için
hata davranışları uygulanıp belgelenmelidir.

## Mevcut kod ile hedef sözleşme arasındaki açık işler (1 Aralık 2026)

| Yer / sorumlu | Mevcut durum | Gerekli uyum |
| --- | --- | --- |
| Takip kodu / Kübra | İzinli kişi videosu worker ile işlendi; kişi kimliği olayda korundu | Farklı açılarda takip kalitesini değerlendirmek |
| Bölge işlevleri / Zeynep | İzinli MP4 üzerinde bölge olayı oluştu; iki köşeli dikdörtgen çizimi ayrı dalda eklendi | Tarayıcıdaki çizim akışını elle kontrol etmek |
| Olay kuralları / Fuat | Olay başlangıcı ve kapanışı tek DB satırında, kanıtla doğrulandı | Yanlış alarm örneklerini değerlendirmek |
| API ve worker / Sude | Analiz `completed` oldu; olay ve JPEG kanıtı API'den okundu | Hata ve yetki akışlarını tamamlamak |
| Veri ve erişim / Sude | Yerel dosya yolları API yanıtından çıkarıldı, kanıt dosyası kimlikle açılıyor | Gerçek görüntülerden önce yetki kontrolü/güvenli erişim tamamlanmalı |
| Eğitim verisi / Beiza | Eğitim betiğinin veri sınıfları ve model çıktısı ortak `helmet_status` biçimiyle doğrulanmadı | Baret modelinin sınıflarını, kullanım koşullarını ve `unknown` davranışını belgelemek |
| Olay değerlendirme / ekip | `feat/zone-review-ui` dalında yerel değerlendirme kaydı ve kanıt üstünde bölge çizimi var | Kullanıcı hesabı ve yetki kontrolüyle değerlendiren kişiyi kaydetmek |

Bir dalın varlığı, ilgili işlevin `main` içinde veya uçtan uca çalıştığı anlamına
gelmez. Açık işler kapatıldığında ilgili kodla birlikte bu tablo ve örnekler de güncellenir.
