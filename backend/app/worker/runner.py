"""Kuyruktaki analizleri API isteğinden ayrı bir süreçte işler."""

import argparse
from collections.abc import Callable, Iterator
from contextlib import contextmanager
import logging
import time
import uuid
from pathlib import Path
from typing import Any

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.config import get_storage_dir
from app.db.analysis_lock import LOCK_NAMESPACE, recover_interrupted
from app.db.database import get_connection
from app.db.passages import save_passage_result
from app.rules.passage_counter import PassageCounter, PassageSummary
from app.schemas.passage import PassageConfig, PassageResult
from app.schemas.rule import CapacitySettings, CombinedRuleSettings, RestrictedEntrySettings
from app.worker.pipeline import AnalysisCancelled, process_video_zones

logger = logging.getLogger(__name__)


@contextmanager
def claim_queued_analysis(analysis_id: int | None = None) -> Iterator[dict[str, Any] | None]:
    """Bir işi kilitleyip running yapar; ikinci worker aynı işi alamaz."""
    with get_connection() as conn:
        recover_interrupted(conn)
        with conn.cursor(row_factory=dict_row) as cur:
            query = (
                "SELECT id, video_id, zone_id, rule_type, rule_settings, passage_config "
                "FROM analyses WHERE status = 'queued'"
            )
            params = ()
            if analysis_id is not None:
                query += " AND id = %s"
                params = (analysis_id,)
            query += " ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1"
            cur.execute(query, params)
            analysis = cur.fetchone()
            if analysis is not None:
                # Oturum kilidi commit sonrasında da bağlantı kapanana kadar kalır.
                cur.execute("SELECT pg_advisory_lock(%s, %s)", (LOCK_NAMESPACE, analysis["id"]))
                cur.execute(
                    """UPDATE analyses SET status = 'running', started_at = NOW(),
                       error_message = NULL WHERE id = %s""",
                    (analysis["id"],),
                )
        conn.commit()
        yield analysis


def load_video_and_zones(video_id: int, zone_id: int | None) -> tuple[str, int, list[dict[str, Any]]]:
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT file_path, organization_id FROM videos WHERE id = %s", (video_id,))
            video = cur.fetchone()
            if video is None:
                raise ValueError("Analizin videosu bulunamadı")
            cur.execute("SELECT id, points FROM zones WHERE video_id = %s AND id = %s", (video_id, zone_id))
            zones = cur.fetchall()
    if not zones:
        raise ValueError("Seçilen bölge bulunamadı")
    return video["file_path"], video["organization_id"], zones


def _to_passage_result(summary: PassageSummary, is_partial: bool) -> PassageResult:
    return PassageResult(
        completed_count=summary.completed_count,
        returned_count=summary.returned_count,
        uncertain_count=summary.uncertain_count,
        is_partial=is_partial,
        passages=[
            {
                "track_id": passage.track_id,
                "start_frame": passage.start_frame,
                "end_frame": passage.end_frame,
                "status": passage.status.value,
            }
            for passage in summary.passages
        ],
    )


def _build_passage_counter(analysis: dict[str, Any]) -> PassageCounter | None:
    raw_config = analysis.get("passage_config")
    if raw_config is None:
        return None
    config = PassageConfig.model_validate(raw_config)
    return PassageCounter(config.start_polygon, config.destination_polygon)


def update_analysis_status(
    analysis_id: int,
    status: str,
    error_message: str | None = None,
    *,
    passage_summary: PassageSummary | None = None,
) -> None:
    if status not in {"completed", "failed", "cancelled"}:
        raise ValueError("Geçersiz bitiş durumu")
    with get_connection() as conn:
        with conn.cursor() as cur:
            if passage_summary is not None:
                row = conn.execute(
                    "SELECT cancel_requested_at FROM analyses WHERE id = %s FOR UPDATE",
                    (analysis_id,),
                ).fetchone()
                if row is None:
                    raise RuntimeError("Analiz durumu güncellenemedi")
                is_partial = status != "completed" or row[0] is not None
                save_passage_result(conn, analysis_id, _to_passage_result(passage_summary, is_partial))
            cur.execute(
                """UPDATE analyses
                   SET status = CASE WHEN cancel_requested_at IS NOT NULL THEN 'cancelled' ELSE %s END,
                       finished_at = NOW(),
                       error_message = CASE WHEN cancel_requested_at IS NULL THEN %s ELSE NULL END
                   WHERE id = %s AND status = 'running'""",
                (status, error_message, analysis_id),
            )
            if cur.rowcount != 1:
                raise RuntimeError("Analiz durumu güncellenemedi")
        conn.commit()


def _write_evidence(frame: Any, analysis_id: int) -> Path:
    if frame is None:
        raise ValueError("Olay kanıtı için video karesi yok")
    import cv2  # API sunucusu, görüntü işleme paketlerini yüklemek zorunda değildir.

    storage_dir = get_storage_dir()
    evidence_dir = storage_dir / "evidence" / str(analysis_id)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    path = evidence_dir / f"{uuid.uuid4().hex}.jpg"
    if not cv2.imwrite(str(path), frame):
        raise OSError("Kanıt karesi kaydedilemedi")
    return path


def _create_event(event: dict[str, Any], evidence_path: Path) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO events
                   (organization_id, analysis_id, video_id, zone_id, track_id,
                    event_type, started_at_s, ended_at_s, evidence_timestamp_s, evidence_path, metadata)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, NULL, %s, %s, %s)
                   RETURNING id""",
                (
                    event["organization_id"], event["analysis_id"], event["video_id"],
                    event["zone_id"], event["track_id"], event["event_type"],
                    event["started_at_s"], event["evidence_timestamp_s"], str(evidence_path),
                    Jsonb(event.get("metadata", {})),
                ),
            )
            event_id = cur.fetchone()[0]
        conn.commit()
    return event_id


def _close_event(event_id: int, ended_at_s: float) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE events SET ended_at_s = %s
                   WHERE id = %s AND ended_at_s IS NULL""",
                (ended_at_s, event_id),
            )
            if cur.rowcount != 1:
                raise RuntimeError("Açık olay kaydı bulunamadı")
        conn.commit()


class EventSink:
    """Bir olayın açılış ve kapanış bildirimlerini aynı DB satırına yazar."""

    def __init__(self) -> None:
        self._event_ids: dict[tuple[int, int, str, int | None, float], int] = {}

    def __call__(self, event: dict[str, Any], frame: Any) -> None:
        key = (event["analysis_id"], event["zone_id"], event["event_type"], event["track_id"], event["started_at_s"])
        if event["ended_at_s"] is None:
            evidence_path = _write_evidence(frame, event["analysis_id"])
            try:
                event_id = _create_event(event, evidence_path)
            except Exception:
                evidence_path.unlink(missing_ok=True)
                raise
            self._event_ids[key] = event_id
        else:
            event_id = self._event_ids.pop(key)
            _close_event(event_id, event["ended_at_s"])


class FrameSink:
    """Analizli video için kutuları küçük gruplar halinde veritabanına yazar."""

    def __init__(self) -> None:
        self._pending: list[dict[str, Any]] = []

    def __call__(self, frame: dict[str, Any]) -> None:
        self._pending.append(frame)
        # Oynatıcı analiz sürerken yeni kutuları görebilsin.
        if len(self._pending) >= 10:
            self.flush()

    def flush(self) -> None:
        if not self._pending:
            return
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.executemany(
                    """INSERT INTO analysis_frames (analysis_id, frame_index, timestamp_s, detections)
                       VALUES (%s, %s, %s, %s)
                       ON CONFLICT (analysis_id, frame_index) DO UPDATE
                       SET timestamp_s = EXCLUDED.timestamp_s, detections = EXCLUDED.detections""",
                    [
                        (item["analysis_id"], item["frame_index"], item["timestamp_s"], Jsonb(item["detections"]))
                        for item in self._pending
                    ],
                )
            conn.commit()
        self._pending.clear()


def run_analysis(
    analysis: dict[str, Any], tracker_factory: Any = None, on_event: Any = None,
    should_cancel: Callable[[], bool] | None = None,
    on_passage_summary: Callable[[PassageSummary], None] | None = None,
) -> None:
    if should_cancel is not None and should_cancel():
        raise AnalysisCancelled
    settings_model = {
        "restricted_entry": RestrictedEntrySettings,
        "capacity_exceeded": CapacitySettings,
        "combined": CombinedRuleSettings,
    }[analysis["rule_type"]]
    rule_settings = settings_model.model_validate(analysis["rule_settings"])
    video_path, organization_id, zones = load_video_and_zones(analysis["video_id"], analysis["zone_id"])
    passage_counter = _build_passage_counter(analysis)
    if tracker_factory is None:
        from app.vision.person_tracker import PersonTracker

        tracker_factory = PersonTracker
    tracker = tracker_factory()
    frames = FrameSink()
    try:
        process_video_zones(
            tracker,
            video_path=video_path,
            analysis_id=analysis["id"],
            organization_id=organization_id,
            video_id=analysis["video_id"],
            zones=zones,
            on_event=on_event if on_event is not None else EventSink(),
            on_frame=frames,
            should_cancel=should_cancel,
            rule_settings=rule_settings,
            passage_counter=passage_counter,
        )
    finally:
        frames.flush()
        if passage_counter is not None and on_passage_summary is not None:
            on_passage_summary(passage_counter.finish())


def cancellation_probe(analysis_id: int) -> Callable[[], bool]:
    next_check = 0.0

    def should_cancel() -> bool:
        nonlocal next_check
        now = time.monotonic()
        if now < next_check:
            return False
        with get_connection() as conn:
            row = conn.execute(
                "SELECT cancel_requested_at FROM analyses WHERE id = %s",
                (analysis_id,),
            ).fetchone()
        next_check = now + 0.25
        return row is None or row[0] is not None

    return should_cancel


def run_once() -> bool:
    with claim_queued_analysis() as analysis:
        if analysis is None:
            return False
        passage_summary: PassageSummary | None = None

        def capture_summary(summary: PassageSummary) -> None:
            nonlocal passage_summary
            passage_summary = summary

        def finalize(status: str, error_message: str | None = None) -> None:
            args = (analysis["id"], status) if error_message is None else (analysis["id"], status, error_message)
            if passage_summary is None:
                update_analysis_status(*args)
            else:
                update_analysis_status(*args, passage_summary=passage_summary)

        try:
            run_analysis(
                analysis,
                should_cancel=cancellation_probe(analysis["id"]),
                on_passage_summary=capture_summary,
            )
        except AnalysisCancelled:
            finalize("cancelled")
        except KeyboardInterrupt:
            finalize("failed", "Analiz kesintiye uğradı. Lütfen yeniden başlatın.")
            raise
        except Exception:
            logger.exception("Analiz %s başarısız oldu", analysis["id"])
            finalize("failed", "Analiz işlenemedi; worker günlüğünü inceleyin.")
        else:
            finalize("completed")
        return True


def main() -> None:
    parser = argparse.ArgumentParser(description="VisionLog analiz worker'ı")
    parser.add_argument("--once", action="store_true", help="Bir sıradaki işi çalıştırıp çık")
    parser.add_argument("--poll-seconds", type=float, default=2.0)
    args = parser.parse_args()
    if args.poll_seconds <= 0:
        parser.error("--poll-seconds sıfırdan büyük olmalıdır")
    logging.basicConfig(level=logging.INFO)
    while True:
        processed = run_once()
        if args.once:
            return
        if not processed:
            time.sleep(args.poll_seconds)


if __name__ == "__main__":
    main()
