BEGIN;
ALTER TABLE zones ADD COLUMN IF NOT EXISTS capacity_settings JSONB;
ALTER TABLE analyses ADD COLUMN IF NOT EXISTS rule_type TEXT NOT NULL DEFAULT 'restricted_entry'
        CHECK (rule_type IN ('restricted_entry', 'capacity_exceeded'));
COMMIT;
