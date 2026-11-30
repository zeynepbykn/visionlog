"""API bölge girişinin geometri kurallarını doğruladığını denetler."""

import pytest
from pydantic import ValidationError

from app.schemas.zone import ZoneCreate


def test_zone_schema_accepts_valid_polygon():
    zone = ZoneCreate(name="Yasak alan", points=[[0.1, 0.1], [0.8, 0.1], [0.8, 0.8]])
    assert len(zone.points) == 3


@pytest.mark.parametrize(
    "points",
    [
        [[0.1, 0.1], [0.9, 0.9], [0.1, 0.9], [0.9, 0.1]],
        [[0.1, 0.1], [0.5, 0.5], [0.9, 0.9]],
    ],
)
def test_zone_schema_rejects_crossing_or_zero_area(points):
    with pytest.raises(ValidationError):
        ZoneCreate(name="Geçersiz", points=points)
