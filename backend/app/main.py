"""VisionLog FastAPI ana giriş noktası."""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.analyses import router as analyses_router
from app.api.videos import router as videos_router
from app.api.zones import router as zones_router

# .env dosyasındaki FRONTEND_ORIGIN ve STORAGE_DIR ayarlarını yükler
load_dotenv()

app = FastAPI(title="VisionLog API", version="0.1.0")

# CORS: Tarayıcıdaki frontend'in (örn. localhost:5173) backend'e istek atmasına izin verir
frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# StaticFiles: storage/ klasöründeki video, önizleme ve kanıt görsellerini
# http://127.0.0.1:8000/storage/... adresinden tarayıcıya sunar
storage_dir = Path(os.getenv("STORAGE_DIR", "../storage")).resolve()
storage_dir.mkdir(parents=True, exist_ok=True)
app.mount("/storage", StaticFiles(directory=str(storage_dir)), name="storage")

# Modüler API rotalarını ana uygulamaya bağlar
app.include_router(videos_router)
app.include_router(zones_router)
app.include_router(analyses_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """API'nin ayakta olduğunu gösterir; DB/model kontrolü değildir."""
    return {"status": "ok", "service": "visionlog-api"}