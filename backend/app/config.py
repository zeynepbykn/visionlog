"""API ve worker için ortak yerel dosya dizini ayarı."""

import os
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]


def get_storage_dir() -> Path:
    """Göreli STORAGE_DIR yolunu çalışma dizininden bağımsız çöz."""
    configured = Path(os.getenv("STORAGE_DIR", "storage"))
    return (configured if configured.is_absolute() else REPO_ROOT / configured).resolve()
