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
    zone_id INTEGER REFERENCES zones(id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'queued'   -- queued, running, completed, failed, cancelled
        CHECK (status IN ('queued', 'running', 'completed', 'failed', 'cancelled')),
    error_message TEXT,                     -- Analiz hata verirse sebebi buraya yazılır
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Analiz sırasında tespit edilen ihlal/olay kayıtlarını tutar
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    organization_id INTEGER,                -- İşletme/kurum kimliği (yetkilendirme fazında organizations tablosuna bağlanacak)
    analysis_id INTEGER NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    -- ON DELETE SET NULL: Bölge silinse bile olay kaydı durur, sadece zone_id boş (NULL) olur
    zone_id INTEGER REFERENCES zones(id) ON DELETE SET NULL,
    track_id INTEGER,                       -- Olayla ilişkili kişinin takip kimliği (belirsizse NULL)
    event_type TEXT NOT NULL,               -- İhlal türü (örn. restricted_entry)
    started_at_s DOUBLE PRECISION NOT NULL, -- Olayın videodaki başlangıç saniyesi
    ended_at_s DOUBLE PRECISION,            -- Olayın videodaki bitiş saniyesi
    evidence_timestamp_s DOUBLE PRECISION,  -- Kanıt karesinin videodaki saniyesi
    confidence DOUBLE PRECISION,            -- Modelin güven skoru (0.0 - 1.0)
    evidence_path TEXT,                     -- Olay anının kanıt görseli dosya yolu
    metadata JSONB,                         -- Ek teknik detaylar (kutu koordinatları vb.)
    review_status TEXT CHECK (review_status IN ('confirmed', 'false_positive')),
    review_note TEXT,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Analizli video tekrar oynatılırken kullanılacak kare/kutu bilgileri.
CREATE TABLE IF NOT EXISTS analysis_frames (
    analysis_id INTEGER NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    frame_index INTEGER NOT NULL,
    timestamp_s DOUBLE PRECISION NOT NULL,
    detections JSONB NOT NULL,
    PRIMARY KEY (analysis_id, frame_index)
);

-- Yerel prototip kullanıcıları ve sunucu tarafında saklanan oturumlar.
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('platform_admin', 'business_admin', 'event_reviewer', 'viewer')),
    password_hash TEXT NOT NULL,
    organization_id INTEGER,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions (user_id);

-- 5. Yabancı anahtar indeksleri (PostgreSQL dış anahtarlara otomatik indeks oluşturmaz)
CREATE INDEX IF NOT EXISTS idx_zones_video_id ON zones (video_id);
CREATE INDEX IF NOT EXISTS idx_analyses_video_id ON analyses (video_id);
CREATE INDEX IF NOT EXISTS idx_events_analysis_id ON events (analysis_id);
CREATE INDEX IF NOT EXISTS idx_events_video_id ON events (video_id);
CREATE INDEX IF NOT EXISTS idx_events_zone_id ON events (zone_id);
