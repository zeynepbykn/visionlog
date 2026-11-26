-- ============================================================================
-- VisionLog Veritabanı Şeması (contracts.md ile uyumlu)
--
-- HATIRLATMA — İki "schema" arasındaki fark:
-- 1) Bu dosya (app/db/schema.sql): PostgreSQL içinde verilerin kalıcı olarak
--    saklanacağı TABLOLARI ve SÜTUNLARI oluşturur (depo planı).
-- 2) app/schemas/*.py dosyaları: FastAPI'ye gelen/giden JSON verilerinin
--    doğru formatta olup olmadığını kontrol eden Pydantic sınıflarıdır (kapı kontrolü).
-- ============================================================================

-- 1. Yüklenen videoların bilgilerini tutar
-- IF NOT EXISTS: Tablo zaten varsa hata vermez, tekrar çalıştırmaya uygundur.
CREATE TABLE IF NOT EXISTS videos (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL,                 -- Yüklenen dosyanın orijinal adı
    file_path TEXT NOT NULL,                -- storage/ içindeki fiziksel dosya yolu
    preview_path TEXT,                      -- Videodan alınan önizleme karesinin yolu
    status TEXT NOT NULL DEFAULT 'uploaded',-- Video durumu (uploaded, processing, ready vb.)
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW() -- Saat dilimi bilgisiyle kayıt zamanı
);

-- 2. Videoların üzerine çizilen yasaklı/izleme bölgelerini tutar
CREATE TABLE IF NOT EXISTS zones (
    id SERIAL PRIMARY KEY,
    -- ON DELETE CASCADE: Bağlı olduğu video silinirse bu bölgeler de otomatik silinir
    video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    name TEXT NOT NULL,                     -- Bölge adı (örn. "Giriş Kapısı")
    points JSONB NOT NULL,                  -- Poligon koordinatları (JSON formatında: [[x1,y1], ...])
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Bir video için başlatılan analiz işlerini ve durumlarını takip eder
CREATE TABLE IF NOT EXISTS analyses (
    id SERIAL PRIMARY KEY,
    video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'pending', -- pending, running, completed, failed
    error_message TEXT,                     -- Analiz hata verirse sebebi buraya yazılır
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Analiz sırasında tespit edilen ihlal/olay kayıtlarını tutar
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    -- ON DELETE SET NULL: Bölge silinse bile olay kaydı durur, sadece zone_id boş (NULL) olur
    zone_id INTEGER REFERENCES zones(id) ON DELETE SET NULL,
    event_type TEXT NOT NULL,               -- İhlal türü (örn. baret_yok, yasakli_bolge)
    timestamp_sec DOUBLE PRECISION NOT NULL,-- Olayın videoda kaçıncı saniyede olduğu
    confidence DOUBLE PRECISION,            -- Modelin güven skoru (0.0 - 1.0)
    evidence_path TEXT,                     -- Olay anının kanıt görseli dosya yolu
    metadata JSONB,                         -- Ek teknik detaylar (kutu koordinatları vb.)
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);