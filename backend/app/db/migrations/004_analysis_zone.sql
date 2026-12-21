-- Eski analizlerin bölgesi kesin olarak bilinmediği için alan boş kalabilir.
ALTER TABLE analyses ADD COLUMN IF NOT EXISTS zone_id INTEGER REFERENCES zones(id) ON DELETE SET NULL;
