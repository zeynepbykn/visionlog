"""Analiz sahipliğini worker'ın PostgreSQL oturumuyla takip eder."""

# Diğer uygulama kilitlerinden ayırmak için iki anahtarlı kilidin ilk değeri.
LOCK_NAMESPACE = 56412


def recover_interrupted(conn, analysis_id: int | None = None) -> None:
    """Yalnızca sahibi kalmamış çalışan işleri sonlandırır."""
    with conn.cursor() as cur:
        query = "SELECT id FROM analyses WHERE status = 'running'"
        if analysis_id is None:
            cur.execute(query)
        else:
            cur.execute(query + " AND id = %s", (analysis_id,))
        for (job_id,) in cur.fetchall():
            cur.execute("SELECT pg_try_advisory_xact_lock(%s, %s)", (LOCK_NAMESPACE, job_id))
            if cur.fetchone()[0]:
                cur.execute(
                    """UPDATE analyses
                       SET status = CASE WHEN cancel_requested_at IS NULL THEN 'failed' ELSE 'cancelled' END,
                           finished_at = NOW(),
                           error_message = CASE WHEN cancel_requested_at IS NULL THEN %s ELSE NULL END
                       WHERE id = %s AND status = 'running'""",
                    ("Analiz kesintiye uğradı. Lütfen yeniden başlatın.", job_id),
                )
