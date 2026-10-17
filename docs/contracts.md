# Entegrasyon sözleşmesi — başlangıç önerisi

İlgili modül sahipleri bu belgeyi birlikte değiştirmeli. Buradaki API'ler henüz
uygulanmadı; yalnızca /health çalıştırılabilir iskelettir.

## Genel kurallar

- Süre: videonun başlangıcından itibaren saniye; işlemcinin geçen süresi değil.
- Koordinatlar: x/y için [0, 1] normalize değerler; başlangıç sol üst.
- Kişi kutusu: bbox_xyxy = [sol, üst, sağ, alt], normalize.
- Bölge: points = [[x, y], ...], en az üç farklı nokta.
- Üyelik: geçici geliştirme işletmesi server tarafında seçilir. Bu yaklaşım
  gerçek yetkilendirme değildir; çok kullanıcılı erişime açılmaz.
- Fizibilitede tek aktif analiz; ikinci istek açık hata almalı veya sırada
  beklemeli. Davranış backend/işçi sahiplerince ilk gün kesinleştirilmeli.

## Takip -> olay motoru

```json
{
  "analysis_id": "example-analysis",
  "frame_index": 125,
  "timestamp_s": 5.0,
  "tracks": [
    {"track_id": 4, "bbox_xyxy": [0.2, 0.1, 0.4, 0.8], "helmet_status": "unknown"}
  ]
}
```

helmet_status: helmet / no_helmet / unknown. Baretin tespit edilmemesi tek
başına no_helmet değildir. Kimlik (analysis_id, track_id) ikilisiyle anlamlıdır.
Alt orta nokta ilk yasak bölge hesabında kullanılacak. Takip kaybı kişinin
kesin çıktığı veya ihlalin çözüldüğü anlamına gelmez; ayrı ele alınmalı.

## Olay kaydı

analysis_id, organization_id, zone_id, track_id, event_type, started_at_s,
ended_at_s (yoksa null), evidence_timestamp_s, evidence_path.

İlk event_type: restricted_entry. Devam eden ihlal her karede yeniden açılmaz.
Kanıt yolu backend içinde kalır; istemciye yetkili bir kaynak kimliği/URL verilir.

## Planlanan HTTP servisleri

| İşlem | Adres |
| --- | --- |
| Video yükle | POST /api/videos |
| Video bilgisi | GET /api/videos/{video_id} |
| Önizleme | GET /api/videos/{video_id}/preview |
| Bölge kaydet | POST /api/videos/{video_id}/zones |
| Analiz başlat | POST /api/analyses |
| Durum sorgula | GET /api/analyses/{analysis_id} |
| Olayları listele | GET /api/analyses/{analysis_id}/events |
| Kanıtı aç | GET /api/events/{event_id}/evidence |

İş durumları: queued / running / completed / failed / cancelled.
Başlatma isteği işi oluşturup döner; HTTP isteği içinde tüm video işlenmez.
Frontend başlangıçta durum sorgulaması kullanır; WebSocket zorunlu değildir.
Dosya boyutu/türü, geçersiz bölge ve hatalı kimlik durumları uygulanıp belgelenmeli.
