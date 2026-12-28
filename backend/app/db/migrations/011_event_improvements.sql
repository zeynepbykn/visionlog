BEGIN;
-- Doğrulanan iş güvenliği olaylarına bağlanan saha bulgusu ve iyileştirme kaydı.
CREATE TABLE IF NOT EXISTS event_improvements (
    event_id INTEGER PRIMARY KEY REFERENCES events(id) ON DELETE CASCADE,
    organization_id INTEGER NOT NULL REFERENCES organizations(id),
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    finding TEXT NOT NULL,
    action_taken TEXT NOT NULL,
    implemented_on DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_event_improvements_organization_id
    ON event_improvements (organization_id);
COMMIT;
