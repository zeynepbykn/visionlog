BEGIN;
ALTER TABLE zones ADD COLUMN IF NOT EXISTS restricted_entry_enabled BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE analyses DROP CONSTRAINT IF EXISTS analyses_rule_type_check;
ALTER TABLE analyses ADD CONSTRAINT analyses_rule_type_check
    CHECK (rule_type IN ('restricted_entry', 'capacity_exceeded', 'combined'));
COMMIT;
