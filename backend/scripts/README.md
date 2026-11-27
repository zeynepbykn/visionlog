# Eğitim ve değerlendirme

Beiza Achmet eğitim/değerlendirme betiklerini buraya ekleyecek. Her betik için
çalıştırma komutu, veri kaynağı, sınıflar, paket sürümleri ve çıktı yeri yazılmalı.
Eğitim betiği şu anda ayrı bir daldadır; seçilen veri kümesi ve model sonucu
`docs/data.md` içinde doğrulanmadan tamamlanmış eğitim olarak gösterilmez.

Model ağırlıkları `artifacts/`, eğitim çıktıları `runs/`, veri setleri `datasets/`
altında yerel tutulabilir; Git'e eklenmez. Dosya yollarını argüman veya ayar ile
alın; kişisel bilgisayar yolunu kodun içine sabitlemeyin.
API anahtarlarını da kodun içine yazmayın; yerel ortam değişkeninden okuyun.

Geliştirme/test çekimlerini oturum bazında ayırın. Test verisiyle eşik seçmeyin.
