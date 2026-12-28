"""Tek bir video analizinde başlangıçtan varışa geçişleri sayar."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Sequence

from app.rules.geometry import (
    bbox_footpoint,
    point_in_prepared_polygon,
    polygons_intersect,
    prepare_polygon,
)


class PassageStatus(StrEnum):
    COMPLETED = "completed"
    RETURNED = "returned"
    UNCERTAIN = "uncertain"


@dataclass(frozen=True)
class Passage:
    track_id: int
    start_frame: int
    end_frame: int
    status: PassageStatus


@dataclass(frozen=True)
class PassageSummary:
    passages: tuple[Passage, ...]

    @property
    def completed_count(self) -> int:
        return self._count(PassageStatus.COMPLETED)

    @property
    def returned_count(self) -> int:
        return self._count(PassageStatus.RETURNED)

    @property
    def uncertain_count(self) -> int:
        return self._count(PassageStatus.UNCERTAIN)

    def _count(self, status: PassageStatus) -> int:
        return sum(passage.status is status for passage in self.passages)


@dataclass
class _Candidate:
    start_frame: int
    left_start: bool = False


class PassageCounter:
    """Tek yön ve birbirinden ayrı iki bölge için takip kimliklerini kullanır.

    Bir kimlik kaybolursa ya da kare atlanırsa açık aday belirsiz kapanır.
    Sonradan görülen iz, yeni bir başlangıç gözlemiyle aday olabilir.
    """

    def __init__(
        self,
        start_polygon: Sequence[Sequence[float]],
        destination_polygon: Sequence[Sequence[float]],
    ) -> None:
        self._start = prepare_polygon(start_polygon)
        self._destination = prepare_polygon(destination_polygon)
        if polygons_intersect(self._start, self._destination):
            raise ValueError("Başlangıç ve varış bölgeleri birbirinden ayrı olmalıdır")

        self._candidates: dict[int, _Candidate] = {}
        self._passages: list[Passage] = []
        self._analysis_id: int | None = None
        self._previous_frame: int | None = None
        self._finished = False

    def process_frame(self, frame_data: dict) -> None:
        """Takip modülünün kare verisini video sırasıyla işler."""
        if self._finished:
            raise RuntimeError("Sonlandırılan sayaç yeni kare kabul etmez")

        analysis_id = frame_data["analysis_id"]
        frame_index = frame_data["frame_index"]
        previous_frame = self._previous_frame
        if previous_frame is not None:
            if analysis_id != self._analysis_id:
                raise ValueError("Geçiş sayacı yalnızca bir analize ait kareleri kabul eder")
            if frame_index <= previous_frame:
                raise ValueError("Kareler artan sırada ve birer kez işlenmelidir")

        positions = {}
        for track in frame_data["tracks"]:
            track_id = track["track_id"]
            if track_id is None:
                continue
            if track_id in positions:
                raise ValueError("Aynı takip kimliği bir karede birden fazla kez kullanılamaz")
            positions[track_id] = bbox_footpoint(track["bbox_xyxy"])

        if previous_frame is not None:
            skipped_frame = frame_index > previous_frame + 1
            for track_id in tuple(self._candidates):
                if skipped_frame or track_id not in positions:
                    self._close(track_id, previous_frame, PassageStatus.UNCERTAIN)

        for track_id, point in positions.items():
            candidate = self._candidates.get(track_id)
            if point_in_prepared_polygon(point, self._start):
                if candidate is not None and candidate.left_start:
                    self._close(track_id, frame_index, PassageStatus.RETURNED)
                    candidate = None
                if candidate is None:
                    self._candidates[track_id] = _Candidate(start_frame=frame_index)
            elif candidate is not None:
                if point_in_prepared_polygon(point, self._destination):
                    self._close(track_id, frame_index, PassageStatus.COMPLETED)
                else:
                    candidate.left_start = True

        self._analysis_id = analysis_id
        self._previous_frame = frame_index

    def finish(self) -> PassageSummary:
        """Video sonunda yolda kalmış adayları belirsiz olarak özetler."""
        if not self._finished:
            if self._previous_frame is not None:
                for track_id, candidate in tuple(self._candidates.items()):
                    if candidate.left_start:
                        self._close(track_id, self._previous_frame, PassageStatus.UNCERTAIN)
            self._candidates.clear()
            self._finished = True
        return PassageSummary(tuple(self._passages))

    def _close(self, track_id: int, frame_index: int, status: PassageStatus) -> None:
        candidate = self._candidates.pop(track_id)
        self._passages.append(Passage(track_id, candidate.start_frame, frame_index, status))
