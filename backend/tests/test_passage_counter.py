"""Tamamlanmış geçişleri, dönüşleri ve belirsiz izleri doğrular."""

import pytest

from app.rules.passage_counter import Passage, PassageCounter, PassageStatus


START = [(0.10, 0.3), (0.25, 0.3), (0.25, 0.7), (0.10, 0.7)]
DESTINATION = [(0.70, 0.3), (0.90, 0.3), (0.90, 0.7), (0.70, 0.7)]


def frame(index, *people, analysis_id=12):
    return {
        "analysis_id": analysis_id,
        "frame_index": index,
        "timestamp_s": index / 25,
        "tracks": [
            {"track_id": track_id, "bbox_xyxy": [x, 0.1, x + 0.04, 0.5]}
            for track_id, x in people
        ],
    }


def test_two_people_complete_independently_and_waiting_does_not_count_again():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.13), (8, 0.16)))
    counter.process_frame(frame(1, (7, 0.40), (8, 0.45)))
    counter.process_frame(frame(2, (7, 0.72), (8, 0.53)))
    counter.process_frame(frame(3, (7, 0.76), (8, 0.78)))
    counter.process_frame(frame(4, (7, 0.80), (8, 0.80)))

    summary = counter.finish()
    assert summary.completed_count == 2
    assert summary.returned_count == summary.uncertain_count == 0
    assert summary.passages == (
        Passage(7, 0, 2, PassageStatus.COMPLETED),
        Passage(8, 0, 3, PassageStatus.COMPLETED),
    )


def test_return_is_recorded_and_new_attempt_with_same_id_can_complete():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.13)))
    counter.process_frame(frame(1, (7, 0.40)))
    counter.process_frame(frame(2, (7, 0.16)))
    counter.process_frame(frame(3, (7, 0.48)))
    counter.process_frame(frame(4, (7, 0.74)))

    summary = counter.finish()
    assert summary.returned_count == 1
    assert summary.completed_count == 1
    assert summary.passages == (
        Passage(7, 0, 2, PassageStatus.RETURNED),
        Passage(7, 2, 4, PassageStatus.COMPLETED),
    )


@pytest.mark.parametrize("reappearing_id", [7, 8])
def test_lost_track_is_uncertain_even_if_someone_appears_at_destination(reappearing_id):
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.13)))
    counter.process_frame(frame(1, (7, 0.40)))
    counter.process_frame(frame(2, (None, 0.50)))
    counter.process_frame(frame(3, (reappearing_id, 0.74)))

    summary = counter.finish()
    assert summary.completed_count == 0
    assert summary.uncertain_count == 1
    assert summary.passages == (Passage(7, 0, 1, PassageStatus.UNCERTAIN),)


def test_skipped_frame_prevents_linking_start_and_destination():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.13)))
    counter.process_frame(frame(2, (7, 0.74)))

    assert counter.finish().passages == (Passage(7, 0, 0, PassageStatus.UNCERTAIN),)


def test_reverse_direction_and_unknown_ids_are_not_counted():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.74), (None, 0.13)))
    counter.process_frame(frame(1, (7, 0.40), (None, 0.40)))
    counter.process_frame(frame(2, (7, 0.13), (None, 0.74)))

    assert counter.finish().passages == ()


def test_finish_keeps_only_open_attempts_that_left_start_and_is_idempotent():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.13), (8, 0.16)))
    counter.process_frame(frame(1, (7, 0.40), (8, 0.16)))

    summary = counter.finish()
    assert summary.passages == (Passage(7, 0, 1, PassageStatus.UNCERTAIN),)
    assert counter.finish() == summary
    with pytest.raises(RuntimeError, match="Sonlandırılan"):
        counter.process_frame(frame(2))


def test_polygon_boundary_counts_as_inside():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.08)))  # Alt orta nokta x=0.10
    counter.process_frame(frame(1, (7, 0.40)))
    counter.process_frame(frame(2, (7, 0.68)))  # Alt orta nokta x=0.70

    assert counter.finish().completed_count == 1


@pytest.mark.parametrize(
    "destination",
    [
        START,
        [(0.25, 0.3), (0.40, 0.3), (0.40, 0.7), (0.25, 0.7)],
        [(0.14, 0.4), (0.20, 0.4), (0.20, 0.6), (0.14, 0.6)],
        [(0.15, 0.0), (0.20, 0.0), (0.20, 0.9), (0.15, 0.9)],
    ],
)
def test_intersecting_or_touching_zones_are_rejected(destination):
    with pytest.raises(ValueError, match="birbirinden ayrı"):
        PassageCounter(START, destination)


def test_rejected_frames_leave_the_counter_usable():
    counter = PassageCounter(START, DESTINATION)
    counter.process_frame(frame(0, (7, 0.13)))

    with pytest.raises(ValueError, match="artan sırada"):
        counter.process_frame(frame(0, (7, 0.74)))
    with pytest.raises(ValueError, match="bir analize"):
        counter.process_frame(frame(1, (7, 0.74), analysis_id=13))
    with pytest.raises(ValueError, match="birden fazla"):
        counter.process_frame(frame(1, (7, 0.74), (7, 0.76)))

    counter.process_frame(frame(1, (7, 0.74)))
    assert counter.finish().passages == (Passage(7, 0, 1, PassageStatus.COMPLETED),)
