"""Geçiş yapılandırması, sonuç sözleşmesi ve worker kayıt sınırları."""
import pytest
from pydantic import ValidationError
from app.schemas.analysis import AnalysisCreate, AnalysisResponse, AnalysisHistoryItem
from app.schemas.passage import PassageConfig, PassageResult
from app.db.passages import save_passage_result

START = [[0.1,0.1],[0.3,0.1],[0.3,0.4],[0.1,0.4]]
END = [[0.6,0.1],[0.9,0.1],[0.9,0.4],[0.6,0.4]]
CONFIG = {"start_polygon": START, "destination_polygon": END}


def result(partial=False):
    return PassageResult(completed_count=1, returned_count=0, uncertain_count=0,
        is_partial=partial, passages=[dict(track_id=7, start_frame=2, end_frame=9, status="completed")])


def test_old_requests_remain_optional_and_two_areas_are_required_together():
    assert AnalysisCreate(video_id=1,zone_id=2).passage_config is None
    assert AnalysisCreate(video_id=1,zone_id=2,passage_config=CONFIG).passage_config.start_polygon == START
    with pytest.raises(ValidationError):
        PassageConfig(start_polygon=START)


@pytest.mark.parametrize("destination", [START,
    [[0.3,0.1],[0.5,0.1],[0.5,0.4],[0.3,0.4]],
    [[0.15,0.15],[0.2,0.15],[0.2,0.2],[0.15,0.2]],
    [[0.2,0.0],[0.4,0.0],[0.4,0.5],[0.2,0.5]]])
def test_overlap_containment_crossing_and_touching_are_rejected(destination):
    with pytest.raises(ValidationError):
        PassageConfig(**{**CONFIG,"destination_polygon":destination})


@pytest.mark.parametrize("points", [[], [[-0.1,0],[0.2,0],[0.2,0.2]],
    [[0,0],[1,1],[0,1],[1,0]], [[0,0],[0,0],[1,1]],
    [[float("nan"),0],[1,0],[1,1]], [[0,0],[float("inf"),0],[1,1]]])
def test_invalid_polygons_are_rejected(points):
    with pytest.raises(ValidationError):
        PassageConfig(**{**CONFIG,"start_polygon":points})


def test_result_requires_matching_counts_valid_frames_and_no_duplicates():
    valid=result().model_dump()
    for changes in [dict(completed_count=2),dict(completed_count=-1),
        dict(passages=[{**valid["passages"][0],"end_frame":1}]),
        dict(completed_count=2,passages=valid["passages"]*2)]:
        with pytest.raises(ValidationError):
            PassageResult(**{**valid,**changes})
    assert PassageResult(completed_count=0,returned_count=0,uncertain_count=0,
        is_partial=False,passages=[]).completed_count == 0


class FakeConnection:
    def __init__(self,status="running",config=CONFIG,previous=None,cancel=None):
        self.row=(status,cancel,config,previous); self.writes=[]
    def execute(self,sql,params):
        if sql.lstrip().startswith("SELECT"):
            return self
        self.writes.append((sql,params))
    def fetchone(self):
        return self.row


def test_worker_save_validates_then_writes_without_committing():
    conn=FakeConnection()
    save_passage_result(conn,12,result())
    assert len(conn.writes)==1
    assert conn.writes[0][1][1]==12
    assert conn.writes[0][1][0].obj == result().model_dump()


@pytest.mark.parametrize("conn", [FakeConnection(status="queued"),FakeConnection(config=None),
    FakeConnection(status="cancelled"),FakeConnection(status="failed"),FakeConnection(cancel="requested")])
def test_worker_rejects_invalid_lifecycle_and_nonpartial_interruption(conn):
    with pytest.raises(ValueError):
        save_passage_result(conn,12,result())
    assert not conn.writes


def test_worker_accepts_partial_and_identical_retry_but_not_overwrite():
    conn=FakeConnection(status="cancelled")
    save_passage_result(conn,12,result(True))
    retry=FakeConnection(previous=result().model_dump())
    save_passage_result(retry,12,result())
    assert not retry.writes
    with pytest.raises(ValueError):
        save_passage_result(retry,12,result(True))


def test_database_roundtrip_history_and_organization_isolation():
    """Gerçek PostgreSQL'de yapılandırma, sonuç ve işletme sınırını doğrular."""
    from app.db.database import get_connection
    from app.main import app
    from app.auth import require_user
    from fastapi.testclient import TestClient
    from psycopg.rows import dict_row
    from psycopg.types.json import Jsonb
    user={"id":1,"role":"business_admin","organization_id":1}
    video_id=None
    app.dependency_overrides[require_user]=lambda:user
    try:
        with get_connection() as conn:
            video_id=conn.execute("INSERT INTO videos (organization_id,filename,file_path) VALUES (1,'passage-test.mp4','not-used') RETURNING id").fetchone()[0]
            zone_id=conn.execute("INSERT INTO zones (video_id,name,points) VALUES (%s,'test',%s) RETURNING id",(video_id,Jsonb(START))).fetchone()[0]
            conn.commit()
        with TestClient(app) as client:
            payload=dict(video_id=video_id,zone_id=zone_id,passage_config=CONFIG)
            bad=client.post('/api/analyses',json={**payload,"passage_config":{**CONFIG,"destination_polygon":START}})
            assert bad.status_code==422
            response=client.post('/api/analyses',json=payload)
            assert response.status_code==201, response.text
            analysis=response.json()
            assert analysis['passage_config']==CONFIG
            assert analysis['passage_result'] is None
            with get_connection() as conn:
                conn.execute("UPDATE analyses SET status='running' WHERE id=%s",(analysis['id'],))
                save_passage_result(conn,analysis['id'],result())
                conn.execute("UPDATE analyses SET status='completed' WHERE id=%s",(analysis['id'],))
                conn.commit()
            detail=client.get(f"/api/analyses/{analysis['id']}")
            assert detail.status_code==200
            assert detail.json()['passage_result']==result().model_dump()
            history=client.get('/api/analyses').json()['items']
            item=next(x for x in history if x['id']==analysis['id'])
            assert item['passage_summary']=={k:v for k,v in result().model_dump().items() if k!='passages'}
            user['organization_id']=999999
            assert client.get(f"/api/analyses/{analysis['id']}").status_code==404
            assert not client.get('/api/analyses').json()['items']
            assert client.post('/api/analyses',json=payload).status_code==404
            user['organization_id']=1
            old=client.post('/api/analyses',json=dict(video_id=video_id,zone_id=zone_id))
            assert old.status_code==201
            assert old.json()['passage_config'] is None
            assert old.json()['passage_result'] is None
    finally:
        app.dependency_overrides.pop(require_user,None)
        if video_id is not None:
            with get_connection() as conn:
                conn.execute('DELETE FROM videos WHERE id=%s',(video_id,))
                conn.commit()
