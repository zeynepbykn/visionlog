"""Yalnızca API başlangıcı; analiz ve veritabanı henüz bağlı değildir."""

from fastapi import FastAPI

app = FastAPI(title="VisionLog API", version="0.1.0")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Sadece API'nin yanıt verdiğini gösterir; DB/model kontrolü değildir."""
    return {"status": "ok", "service": "visionlog-api"}
