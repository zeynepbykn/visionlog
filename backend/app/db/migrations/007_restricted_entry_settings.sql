BEGIN;
ALTER TABLE zones ADD COLUMN IF NOT EXISTS rule_settings JSONB NOT NULL DEFAULT '{"min_consecutive_frames": 3, "missing_timeout_s": 2.0, "min_outside_s": 0.5}'::jsonb;
ALTER TABLE analyses ADD COLUMN IF NOT EXISTS rule_settings JSONB NOT NULL DEFAULT '{"min_consecutive_frames": 3, "missing_timeout_s": 2.0, "min_outside_s": 0.5}'::jsonb;
COMMIT;
