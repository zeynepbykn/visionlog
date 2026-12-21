-- Mevcut yerel veritabanına olay değerlendirme alanlarını ekler.
ALTER TABLE events ADD COLUMN IF NOT EXISTS review_status TEXT;
ALTER TABLE events ADD COLUMN IF NOT EXISTS review_note TEXT;
ALTER TABLE events ADD COLUMN IF NOT EXISTS reviewed_at TIMESTAMPTZ;
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'events_review_status_check') THEN
        ALTER TABLE events ADD CONSTRAINT events_review_status_check
            CHECK (review_status IN ('confirmed', 'false_positive'));
    END IF;
END $$;
