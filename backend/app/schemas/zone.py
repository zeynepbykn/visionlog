"""Bölge (Zone) API'si için Pydantic giriş/çıkış şemaları."""

from datetime import datetime
from pydantic import BaseModel, Field, field_validator, model_validator

from app.rules.geometry import prepare_polygon


class ZoneCreate(BaseModel):
    """Frontend'den yeni bölge oluştururken beklenen JSON formatı."""

    # min_length=1: Boş isim gönderilmesini engeller
    name: str = Field(..., min_length=1)
    # Poligon çizmek için en az 3 köşe noktası ([x, y]) gerekir
    points: list[list[float]] = Field(..., min_length=3)

    restricted_entry_enabled: bool = True
    max_people: int | None = Field(default=None, ge=0, strict=True)

    @model_validator(mode="after")
    def validate_rules(self):
        if not self.restricted_entry_enabled and self.max_people is None:
            raise ValueError("Bölge için en az bir kural seçin.")
        return self

    @field_validator("points")
    @classmethod
    def validate_normalized_points(cls, points: list[list[float]]) -> list[list[float]]:
        """Koordinatların [0, 1] aralığında [x, y] çiftleri ve en az 3 farklı nokta olduğunu doğrular."""
        unique_points: set[tuple[float, float]] = set()

        for pt in points:
            if len(pt) != 2:
                raise ValueError("Her nokta tam olarak 2 değerden ([x, y]) oluşmalıdır.")
            x, y = pt
            if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
                raise ValueError("Koordinatlar 0 ile 1 arasında normalize değerler olmalıdır.")
            unique_points.add((x, y))

        if len(unique_points) < 3:
            raise ValueError("Bölge en az 3 farklı noktadan oluşmalıdır.")

        # Arayüzün erken uyarısına güvenilmez; API de geçersiz çokgeni reddeder.
        prepare_polygon(points)

        return points


class ZoneResponse(BaseModel):
    """API'nin istemciye döndüreceği standart bölge formatı."""

    id: int
    video_id: int
    name: str
    points: list[list[float]]
    restricted_entry_enabled: bool
    max_people: int | None
    created_at: datetime
