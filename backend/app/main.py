"""VisionLog FastAPI ana giriş noktası."""
"""bu ana sunucu listesi yani dallanan rotaları moduler olarak ekliycez"""
from fastapi import FastAPI
from app.api.videos import router as videos_router
from app.api.videos import router as videos_router
from app.api.zones import router as zones_router
from app.api.analyses import router as analyses_router

app = FastAPI(title="VisionLog API", version="0.1.0")



app.include_router(videos_router)
app.include_router(zones_router)
app.include_router(analyses_router)

@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """pythonda tip aslında donus belirtiyo bu satır"""
    """API'nin ayakta olduğunu gösterir; DB/model kontrolü değildir."""
    return {"status": "ok", "service": "visionlog-api"}