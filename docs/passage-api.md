# Geçiş sayımı API ve veritabanı sözleşmesi

Bu dal güncel main üzerine yalnızca API, şema ve sonuç saklama desteği ekler.
Sayaç (#13), çizim (#15), worker çağrısı ve sonuç ekranı bu değişikliğe dahil değildir.

## Kurulum

API ve worker kapalıyken mevcut veritabanını yedekleyip
`backend/app/db/migrations/010_passage_counting.sql` geçişini uygulayın.
Yeni kurulumda güncel `schema.sql` yeterlidir. Eski analizlerin iki yeni alanı NULL kalır.
Geçiş tekrar uygulanabilir; mevcut uygulama veritabanına bu çalışma sırasında uygulanmadı.

## Analiz isteği

Mevcut POST `/api/analyses` gövdesine isteğe bağlı olarak:

```json
{
  "video_id": 1,
  "zone_id": 2,
  "passage_config": {
    "start_polygon": [[0.1,0.1],[0.3,0.1],[0.3,0.4],[0.1,0.4]],
    "destination_polygon": [[0.6,0.1],[0.9,0.1],[0.9,0.4],[0.6,0.4]]
  }
}
```

Alanlar birlikte gönderilir; ayrı, değmeyen, geçerli normalize çokgenler olmalıdır.
Hatalı yapılandırma 422 döndürür. Yapılandırma verilmezse eski analiz akışı korunur.
Alanlar `analyses.passage_config` içinde o analize ait değişmez görüntü olarak saklanır.
İstek, detay ve etkin analiz yanıtları `passage_config` ve `passage_result` içerir.
Geçmiş listesi yalnızca `passage_summary` döndürür.

## Worker bağlantısı (Fuat)

Worker iş yüklerken `passage_config` alanını da okumalıdır. Değer NULL ise sayacı
oluşturmamalıdır. Yapılandırma varsa #13'teki sayaca bütün kareleri sırayla iletir.
Sonlandırmada `finish()` çıktısından aşağıdaki modeli oluşturur:

```python
from app.schemas.passage import PassageResult
from app.db.passages import save_passage_result

result = PassageResult(
    completed_count=summary.completed_count,
    returned_count=summary.returned_count,
    uncertain_count=summary.uncertain_count,
    is_partial=False,  # hata veya durdurma durumunda True
    passages=[dict(track_id=p.track_id, start_frame=p.start_frame,
                   end_frame=p.end_frame, status=p.status.value)
              for p in summary.passages],
)
# Aynı işlemde: kaydetme, nihai analiz durumu ve commit.
save_passage_result(conn, analysis_id, result)
```

Kayıt işlevi commit yapmaz. Worker sonuç ve nihai durumu aynı veritabanı işleminde
kaydetmeli; kilit altında durdurma isteğini yeniden kontrol edip gerekiyorsa
`is_partial=True` kullanmalıdır. Tamamlanan analiz normal sonuç, durdurulan/başarısız
analiz kısmi sonuç taşır. Sayaç henüz oluşturulamadıysa sonuç NULL kalır; sıfır sonuç
üretilmez. API, sonuç yazmak için dışarıdan çağrılabilir bir uç açmaz.
Aynı sonuçla kayıt tekrarı zararsızdır, farklı sonuçla üzerine yazma reddedilir.

## Sonuç

```json
{
  "completed_count": 1,
  "returned_count": 0,
  "uncertain_count": 0,
  "is_partial": false,
  "passages": [{"track_id":7,"start_frame":2,"end_frame":9,"status":"completed"}]
}
```

Sayılar tekil kayıtlarla uyuşmalıdır. Sayım yapılmadıysa sonuç NULL; çalışıp hiç
geçiş bulmadıysa sayılar sıfır, passages boş listedir. Geçmişte tekil kayıtlar bulunmaz.
Erişim mevcut video/işletme yetki denetimlerini kullanır. Bu sürüm ihlalli geçiş
sayısı, yasak giriş oranı veya önce-sonra karşılaştırması üretmez.
