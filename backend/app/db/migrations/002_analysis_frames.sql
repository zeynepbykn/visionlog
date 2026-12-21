-- Mevcut yerel veritabanında analizli video kare bilgilerini saklar.
CREATE TABLE IF NOT EXISTS analysis_frames (
    analysis_id INTEGER NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    frame_index INTEGER NOT NULL,
    timestamp_s DOUBLE PRECISION NOT NULL,
    detections JSONB NOT NULL,
    PRIMARY KEY (analysis_id, frame_index)
);
