"""Ortak normalize koordinat kurallarını örneklerle denetler."""

import pytest

from app.rules import geometry
from app.rules.geometry import (
    bbox_footpoint,
    build_zone_frame_result,
    count_people_in_polygon,
    person_in_polygon,
    point_in_polygon,
    prepare_polygon,
)


ZONE = [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]


def test_bottom_centre_decides_membership_not_box_centre():
    box = [0.4, 0.0, 0.6, 0.3]
    assert bbox_footpoint(box) == (0.5, 0.3)
    assert person_in_polygon(box, ZONE)


def test_only_people_inside_or_on_boundary_are_counted():
    boxes = [
        [0.4, 0.0, 0.6, 0.3],  # Alt orta nokta içeride.
        [0.0, 0.0, 0.2, 0.3],  # Alt orta nokta dışarıda.
        [0.1, 0.1, 0.3, 0.5],  # Alt orta nokta sol sınırda.
    ]
    assert count_people_in_polygon(boxes, ZONE) == 2
    assert count_people_in_polygon([], ZONE) == 0


@pytest.mark.parametrize(
    ("point", "expected"),
    [
        ((0.5, 0.5), True),
        ((0.1, 0.5), False),
        ((0.2, 0.5), True),
        ((0.2, 0.2), True),
        ((0.8, 0.8), True),
    ],
)
def test_inside_outside_and_boundary(point, expected):
    assert point_in_polygon(point, ZONE) is expected


def test_concave_zone_excludes_its_notch():
    concave = [(0.1, 0.1), (0.9, 0.1), (0.9, 0.9), (0.6, 0.9), (0.6, 0.4), (0.4, 0.4), (0.4, 0.9), (0.1, 0.9)]
    assert point_in_polygon((0.3, 0.7), concave)
    assert not point_in_polygon((0.5, 0.7), concave)


@pytest.mark.parametrize(
    "zone",
    [
        [(0, 0), (1, 0)],
        [(0, 0), (1, 0), (1, 0)],
        [(0, 0), (0.5, 0.5), (1, 1)],
        [(0, 0), (1.1, 0), (1, 1)],
        [(0.1, 0.1), (0.9, 0.9), (0.9, 0.1), (0.1, 0.8)],
    ],
)
def test_invalid_zone_is_rejected(zone):
    with pytest.raises(ValueError):
        point_in_polygon((0.5, 0.5), zone)


def test_invalid_box_is_rejected():
    with pytest.raises(ValueError):
        bbox_footpoint([0.6, 0.2, 0.4, 0.8])


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_box_coordinate_is_rejected(invalid):
    with pytest.raises(ValueError):
        bbox_footpoint([0.1, 0.1, invalid, 0.8])


def test_zone_frame_result_preserves_ids_and_counts_people_on_boundary():
    frame_data = {
        "analysis_id": 12,
        "frame_index": 125,
        "timestamp_s": 5.0,
        "tracks": [
            {"track_id": 4, "bbox_xyxy": [0.4, 0.0, 0.6, 0.3], "helmet_status": "unknown"},
            {"track_id": 5, "bbox_xyxy": [0.0, 0.1, 0.2, 0.3], "helmet_status": "helmet"},
            {"track_id": None, "bbox_xyxy": [0.1, 0.1, 0.3, 0.5], "helmet_status": "unknown"},
        ],
    }

    result = build_zone_frame_result(frame_data, 7, prepare_polygon(ZONE))

    assert result == {
        "analysis_id": 12,
        "frame_index": 125,
        "timestamp_s": 5.0,
        "zone_id": 7,
        "track_states": [
            {"track_id": 4, "in_zone": True},
            {"track_id": 5, "in_zone": False},
            {"track_id": None, "in_zone": True},
        ],
        "person_count": 2,
    }


def test_empty_frame_has_no_people():
    frame_data = {"analysis_id": 12, "frame_index": 126, "timestamp_s": 5.04, "tracks": []}

    result = build_zone_frame_result(frame_data, 7, prepare_polygon(ZONE))

    assert result["track_states"] == []
    assert result["person_count"] == 0
    assert result["frame_index"] == 126


def test_prepared_polygon_is_reused_without_revalidating_each_frame(monkeypatch):
    prepared_polygon = prepare_polygon(ZONE)

    def unexpected_validation(_points):
        raise AssertionError("Bölge her karede yeniden doğrulanmamalı")

    monkeypatch.setattr(geometry, "_polygon", unexpected_validation)
    for frame_index in (0, 1):
        frame_data = {
            "analysis_id": 12,
            "frame_index": frame_index,
            "timestamp_s": frame_index / 25,
            "tracks": [{"track_id": 4, "bbox_xyxy": [0.4, 0.0, 0.6, 0.3]}],
        }
        result = build_zone_frame_result(frame_data, 7, prepared_polygon)
        assert result["person_count"] == 1


def test_prepare_polygon_rejects_invalid_zone():
    with pytest.raises(ValueError):
        prepare_polygon([(0, 0), (1, 0)])
