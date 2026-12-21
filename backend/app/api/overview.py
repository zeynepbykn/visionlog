"""İşletme yöneticisinin bekleyen olaylarını ve son analizlerini özetler."""

from fastapi import APIRouter, Depends
from psycopg.rows import dict_row
from pydantic import BaseModel

from app.auth import require_editor
from app.db.database import get_connection
from app.schemas.analysis import AnalysisHistoryItem

router = APIRouter(prefix="/api/overview", tags=["overview"])


class PendingEvent(BaseModel):
    id: int
    analysis_id: int
    event_type: str
    video_name: str
    zone_name: str | None
    evidence_timestamp_s: float | None
    started_at_s: float


class OrganizationOverview(BaseModel):
    organization_name: str
    pending_count: int
    pending_events: list[PendingEvent]
    recent_analyses: list[AnalysisHistoryItem]


@router.get("", response_model=OrganizationOverview)
def get_overview(user: dict = Depends(require_editor)):
    organization_id = user["organization_id"]
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT name FROM organizations WHERE id = %s", (organization_id,))
            organization = cur.fetchone()
            cur.execute(
                """SELECT e.id, e.analysis_id, e.event_type, e.started_at_s, e.evidence_timestamp_s,
                          v.filename AS video_name, z.name AS zone_name, COUNT(*) OVER () AS total
                   FROM events e
                   JOIN analyses a ON a.id = e.analysis_id AND a.video_id = e.video_id
                   JOIN videos v ON v.id = a.video_id
                   LEFT JOIN zones z ON z.id = e.zone_id AND z.video_id = v.id
                   WHERE v.organization_id = %s AND e.organization_id = %s
                         AND e.review_status IS NULL
                   ORDER BY e.created_at DESC, e.id DESC LIMIT 6""",
                (organization_id, organization_id),
            )
            pending = cur.fetchall()
            cur.execute(
                """SELECT a.id, a.video_id, v.filename AS video_name, z.name AS zone_name,
                          a.rule_type, a.status, a.created_at
                   FROM analyses a JOIN videos v ON v.id = a.video_id
                   LEFT JOIN zones z ON z.id = a.zone_id AND z.video_id = v.id
                   WHERE v.organization_id = %s AND a.status IN ('completed', 'failed', 'cancelled')
                   ORDER BY a.id DESC LIMIT 5""",
                (organization_id,),
            )
            recent = cur.fetchall()

    return {
        "organization_name": organization["name"],
        "pending_count": pending[0]["total"] if pending else 0,
        "pending_events": pending,
        "recent_analyses": recent,
    }
