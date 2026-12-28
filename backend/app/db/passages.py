"""Worker içinden aynı bağlantı/işlemle çağrılacak geçiş sonucu kaydı."""
from psycopg.types.json import Jsonb
from app.schemas.passage import PassageResult


def save_passage_result(conn, analysis_id: int, result: PassageResult) -> None:
    """Sonucu bir kez kaydeder; commit çağıran worker'a aittir.

    Normal bitişte is_partial=False, hata/durdurmada True gönderilmelidir.
    İstemcinin çağırabileceği bir HTTP yazma ucu değildir.
    """
    result = PassageResult.model_validate(result.model_dump())
    row = conn.execute(
        """SELECT status, cancel_requested_at, passage_config, passage_result
           FROM analyses WHERE id = %s FOR UPDATE""", (analysis_id,),
    ).fetchone()
    if row is None:
        raise ValueError("Analiz bulunamadı.")
    if isinstance(row, dict):
        status, cancel, config, previous = (row[k] for k in
            ("status", "cancel_requested_at", "passage_config", "passage_result"))
    else:
        status, cancel, config, previous = row
    if config is None:
        raise ValueError("Bu analizde geçiş sayımı yapılandırılmamış.")
    if status == "queued":
        raise ValueError("Başlamamış analiz için sonuç kaydedilemez.")
    if (cancel is not None or status in {"failed", "cancelled"}) and not result.is_partial:
        raise ValueError("Durdurulan veya başarısız analizin sonucu kısmi olmalıdır.")
    payload = result.model_dump()
    if previous is not None:
        if previous == payload:
            return
        raise ValueError("Kaydedilmiş geçiş sonucu değiştirilemez.")
    conn.execute("UPDATE analyses SET passage_result = %s WHERE id = %s",
                 (Jsonb(payload), analysis_id))
