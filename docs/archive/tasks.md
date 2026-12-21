# Güncel görevler ve ders takvimi

Bu belge, teslim edilen fizibilite raporundaki görev dağılımını izler. Görevler
ve ortak kararlar `docs/` içinde kaydedilir; haftada bir ekip toplantısında
ilerleme ve modül bağlantıları değerlendirilir. Aşağıdaki çıktılar hedef veya
çalışma durumudur, tamamlanmış özellik iddiası değildir.

## 21–27 Kasım 2026 çalışma haftası

| Tarih | Sorumlu | Planlanan iş ve kontrol edilecek çıktı |
| --- | --- | --- |
| 21 Kasım | Zeynep Baykan | Normalize kişi kutusunun alt orta noktası ve çokgen üyeliği; içerisi, dışarısı, sınır ve geçersiz bölge testleri. Geometri işlevleri ve testler çalışma dalına eklendi. |
| 22–23 Kasım | Kübra Topcu | MP4'ten kişi kutusu, takip kimliği, kare ve video zamanı içeren örnek çıktı; biçimi `contracts.md` ile karşılaştırma. |
| 23–24 Kasım | Zeynep Baykan | Kübra'nın çıktısından bölge içi/dışı ve bölgedeki kişi sayısını hesaplama; sonucu Fuat'a aktarma. |
| 23–25 Kasım | Fuat Efe Özdemir | Ardışık bölge sonuçlarından ilk giriş olayını oluşturma, devam eden olayın tekrar kaydını önleme; olay listesi ve kanıt inceleme ekranına başlama. |
| 23–26 Kasım | Sude Özbay | Video yükleme/önizleme, bölge kaydı ve analiz işinin API biçimleri; PostgreSQL ve dosya kayıt akışının ilk bağlantıları. |
| 24–26 Kasım | Zeynep Baykan | Vue ile video yükleme ve bölge çizme/temizleme ekranları; önizleme ile normalize noktaların uyumunu deneme. |
| 21–27 Kasım | Beiza Achmet | Veri kaynağı ve kullanım koşullarını kaydetme; baret modeli için ilk eğitim/deneme ve doğru-yanlış örneklerini belgeleme. |
| 26–27 Kasım | Tüm ekip | Kübra → Zeynep → Fuat → Sude veri akışını mevcut parçalarla deneme; eksikleri ve test sonuçlarını kaydetme. |

Kübra'nın takip çıktısı veya Sude'nin API'si hazır değilse ilgili modül, açıkça
örnek olduğu belirtilen verilerle denenebilir. Bu deneme gerçek video veya
tamamlanmış uçtan uca analiz sonucu olarak sunulmaz. Video ve veri izinleri
`data.md` içinde izlenir; ortak veri biçimi `contracts.md` içindedir.

## 27 Kasım'da depoda doğrulanan durum

| Sorumlu | Doğrulanan durum | Sıradaki bağlantı |
| --- | --- | --- |
| Zeynep | Bölge geometrisi ve kişi sayımı kendi dalına gönderildi; 17 geometri testi geçti. Yerel MP4 önizleme ve köşe çizme ekranı derlendi. | Kübra'nın kare çıktısını bölge hesabına, ardından Sude'nin yükleme/bölge API'sine bağla. |
| Kübra | `main`de kişi takip kodu var; çıktı alan adları `docs/contracts.md` ile henüz aynı değil. | Kare verisi ve baret durumunu ortak biçime dönüştür; Zeynep/Fuat'la örnek kare dene. |
| Fuat | Olay motorunun ortak kare sonucunu kullanan bir birleşimi `main`de doğrulanmadı. | `track_states` girdisinden tekrar etmeyen ilk yasak bölge olayını üret. |
| Sude | Video, bölge, analiz ve olay API'lerinin ilk kodu kendi dalında; `main`e alınmadı. | Veri alanları, iş durumları, dosya erişimi ve arka plan işi için sözleşme farklarını kapat. |
| Beiza | Eğitim betiği ayrı dalda; baret verisinin sınıfları ve model başarısı burada doğrulanmadı. | Veri kaynağını ve sınıfları kaydet; dalda kayıtlı API anahtarını iptal edip yenile. |

Bu tablo yalnızca incelenen depo durumudur; ekip üyelerinin kendi bilgisayarında
henüz gönderilmemiş çalışmaları hakkında karar vermez. Her açık işin teknik
ayrıntısı `docs/contracts.md` içindedir.

## 30 Kasım'da Zeynep dalında doğrulanan durum

`feat/zeynep-zone-geometry` dalında hazırlanmış çokgenle kare sonucu üretimi,
yerel MP4 önizlemesi, bölge çizimi, video yükleme ve bölge kaydetme istekleri
bulunur. Bu dalda backend testleri (sağlık kontrolü dahil 22 test), beş frontend
testi ve frontend derlemesi geçti. API ve veritabanı Sude'nin ayrı dalında olduğu
için gerçek video yükleme/bölge kaydetme işlemleri henüz uçtan uca doğrulanmadı.
Kübra'nın sözleşme biçimindeki kare çıktısı PR #5 ile `integration/first-flow`
dalına alındı. Bu çıktıyı bölge hesabına, ardından Fuat'ın olay motoruna bağlamak
ortak entegrasyon işidir. Bu işler tamamlanmış olarak işaretlenmez.

## İlk akışın entegrasyon durumu

Kübra, Zeynep, Fuat ve Sude dalları `integration/first-flow` dalında birleşti.
`feat/first-flow-wiring` dalındaki ayrı bağlantı, takip karelerinden bölge hesabı
ve `restricted_entry` olay bildirimlerini üretir. Aynı dalda ayrı worker,
başlangıç/kapanış olay kaydı, kanıt dosyası üretimi ve analiz/olay arayüzü de
eklendi. Yerel PostgreSQL, sahte kare ve JPEG kanıtını kapsayan 41 backend testi,
6 frontend testi ve frontend derlemesi geçti. Sentetik MP4 gerçek modelle
işlenip olaysız `completed` oldu; gerçek kişi içeren izinli bir klipte olay
tespiti ve tarayıcı akışı henüz doğrulanmadı. Bu iki kontrol tamamlanmadan
çalışır bütünleşik sürüm olarak `main`e alınmaz. Görüntü erişimi için yetki
kontrolü tamamlanmadığından gerçek fabrika görüntüleriyle kullanılmaz.

## Ders kilometre taşları

| Teslim | Planlanan zaman |
| --- | --- |
| Proje öneri raporu | 4. hafta; teslim edildi |
| Fizibilite raporu | 9. hafta; teslim edildi |
| İsterler Raporu | 10–11. haftalar; Şube 2 duyurusuna göre 2 Aralık 2026, 23:59 |
| TEYDEB öneri dosyası | 13. hafta, 15–16 Aralık 2026 |
| Sunum ve final raporu | 14–15. haftalar, 22–30 Aralık 2026 |

İsterler çalışmasıyla prototip geliştirme aynı haftalarda ilerler. Temel
MP4 → kişi takibi → bölge olayı → kayıt → web ekranı zinciri önce birleştirilir;
baret ve kapasite kuralları sonraki geliştirme aşamasında ele alınır.

## İşin tamamlanma kaydı

Her görev için sorumlu üye, çalıştırma veya kontrol adımını, gözlenen sonucu,
bilinen eksiği ve ilgili commit/PR bilgisini burada ya da bağlantılı bir
`docs/` notunda tutar. Tamamlanmayan modüller çalışıyor gibi işaretlenmez.
