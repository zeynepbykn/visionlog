"""Ortak normalize koordinat kurallarını örneklerle denetler."""

import pytest

from app.rules.geometry import (
    bbox_footpoint,
    count_people_in_polygon,
    person_in_polygon,
    point_in_polygon,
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
