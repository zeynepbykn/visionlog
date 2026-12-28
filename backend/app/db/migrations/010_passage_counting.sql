BEGIN;
-- Geçiş alanları analiz anının görüntüsüdür; eski analizlerde NULL kalır.
ALTER TABLE analyses ADD COLUMN IF NOT EXISTS passage_config JSONB;
ALTER TABLE analyses ADD COLUMN IF NOT EXISTS passage_result JSONB;
COMMIT;
