"""Kişilerin bölgeye göre konumunu normalize koordinatlarla hesaplar.

Tüm noktalar sol üst köşeyi başlangıç kabul eder ve 0 ile 1 arasında değer alır.
Ekip sözleşmesine göre bölge sınırındaki nokta içeride sayılır.
"""

from math import isfinite  # NaN ve sonsuz değerleri reddetmek için kullanılır.
from numbers import Real
from typing import Sequence  # Liste ve demet gibi sıralı değerlerin türü.

Point = tuple[float, float]  # Bir nokta: (x, y).
PreparedPolygon = tuple[Point, ...]  # Analiz boyunca yeniden kullanılacak köşeler.
EPSILON = 1e-12  # Ondalık hesaplarda sıfıra çok yakın değerleri ayırır.


def _point(value: Sequence[float], name: str) -> Point:
    """İki koordinatı kontrol eder ve (x, y) olarak döndürür."""
    if isinstance(value, (str, bytes)) or len(value) != 2:
        raise ValueError(f"{name} tam olarak iki koordinat içermelidir")

    x, y = value
    for coordinate in (x, y):  # Önce x, sonra y kontrol edilir.
        if isinstance(coordinate, bool) or not isinstance(coordinate, Real):
            raise ValueError(f"{name} koordinatları sayı olmalıdır")
        if not isfinite(coordinate):
            raise ValueError(f"{name} koordinatları sonlu sayı olmalıdır")
        if coordinate < 0 or coordinate > 1:
            raise ValueError(f"{name} koordinatları 0 ile 1 arasında olmalıdır")

    return float(x), float(y)

def _polygon(points: Sequence[Sequence[float]]) -> list[Point]:
    """Kullanıcının çizdiği bölgenin geçerli bir çokgen olduğunu denetler."""
    vertices = []  # Doğrulanmış köşeler burada birikir.
    for point in points:
        vertices.append(_point(point, "bölge noktası"))

    # set(vertices) tekrar eden köşeleri tekilleştirir; tekrar varsa bölge reddedilir.
    if len(vertices) < 3 or len(set(vertices)) != len(vertices):
        raise ValueError("bölgenin en az üç farklı köşesi olmalıdır")

    # Köşeleri sırayla bağlayıp şeklin alanının iki katını hesapla.
    twice_area = 0.0
    for index in range(len(vertices)):
        current = vertices[index]
        following = vertices[(index + 1) % len(vertices)]  # Son köşeden ilkine dönülür.
        twice_area += current[0] * following[1] - following[0] * current[1]

    if abs(twice_area) < EPSILON:
        raise ValueError("bölge sıfırdan büyük bir alan kaplamalıdır")

    # Komşu olmayan kenarlar kesişirse çizilen bölge geçersizdir.
    for first in range(len(vertices)):
        # İlk kenarın uçları.
        a = vertices[first]
        b = vertices[(first + 1) % len(vertices)]
        # Karşılaştırılacak ikinci kenarlar.
        for second in range(first + 1, len(vertices)):
            # Komşu kenarlar ortak köşede buluşur; bu kesişme normaldir.
            komsu = second == first + 1 or (
                first == 0 and second == len(vertices) - 1
            )
            if komsu:
                continue

            c = vertices[second]
            d = vertices[(second + 1) % len(vertices)]
            if _segments_intersect(a, b, c, d):
                raise ValueError("bölgenin kenarları birbirini kesmemelidir")

    return vertices


def prepare_polygon(points: Sequence[Sequence[float]]) -> PreparedPolygon:
    """Bölgeyi bir kez doğrular ve kareler boyunca kullanılacak köşeleri döndürür."""
    return tuple(_polygon(points))


# Hem kenar kesişiminde hem de noktanın sınırda olup olmadığında kullanılır.
def _orientation(p: Point, q: Point, r: Point) -> float:
    """r noktasının p-q doğrusuna göre hangi tarafta olduğunu hesaplar."""
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

def _point_on_segment(point: Point, start: Point, end: Point) -> bool:
    """Noktanın iki uç arasındaki doğru parçasında olup olmadığını denetler."""
    if abs(_orientation(start, end, point)) >= EPSILON:
        return False

    x, y = point
    # Nokta, kenarın iki ucu arasında da kalmalıdır. min/max çizim yönünden bağımsızdır.
    return (
        min(start[0], end[0]) <= x <= max(start[0], end[0])
        and min(start[1], end[1]) <= y <= max(start[1], end[1])
    )


def _segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool:
    """a-b ve c-d kenarlarının kesişip kesişmediğini denetler."""
    c_side = _orientation(a, b, c)  # c noktasının a-b doğrusuna göre tarafı.
    d_side = _orientation(a, b, d)
    a_side = _orientation(c, d, a)
    b_side = _orientation(c, d, b)

    # Her kenarın uçları diğer kenarın iki farklı tarafında mı?
    c_and_d_opposite = (c_side > EPSILON and d_side < -EPSILON) or (
        c_side < -EPSILON and d_side > EPSILON
    )
    a_and_b_opposite = (a_side > EPSILON and b_side < -EPSILON) or (
        a_side < -EPSILON and b_side > EPSILON
    )
    if c_and_d_opposite and a_and_b_opposite:
        return True

    # Bir kenarın ucu diğer kenarın üzerinde ise de kesişme vardır.
    if _point_on_segment(c, a, b) or _point_on_segment(d, a, b):
        return True
    if _point_on_segment(a, c, d) or _point_on_segment(b, c, d):
        return True
    return False


def bbox_footpoint(bbox_xyxy: Sequence[float]) -> Point:
    """Normalize edilmiş kişi kutusunun alt orta noktasını döndürür."""
    if isinstance(bbox_xyxy, (str, bytes)) or len(bbox_xyxy) != 4:
        raise ValueError("kişi kutusu dört koordinat içermelidir")

    left, top = _point(bbox_xyxy[:2], "kutunun sol üst köşesi")
    right, bottom = _point(bbox_xyxy[2:], "kutunun sağ alt köşesi")
    if left >= right or top >= bottom:
        raise ValueError("kişi kutusunun genişliği ve yüksekliği sıfırdan büyük olmalıdır")

    middle_x = (left + right) / 2
    return middle_x, bottom


def _point_in_prepared_polygon(point: Point, vertices: PreparedPolygon) -> bool:
    """Önceden doğrulanmış köşelerde noktanın yerini hesaplar."""
    x, y = point
    inside = False

    for index in range(len(vertices)):
        start = vertices[index]
        end = vertices[(index + 1) % len(vertices)]

        # Bölgenin kenarındaki nokta içeride kabul edilir.
        if _point_on_segment((x, y), start, end):
            return True

        # Noktadan sağa çizilen yatay ışın bu kenarı kesiyor mu?
        edge_crosses_height = (start[1] > y) != (end[1] > y)
        if not edge_crosses_height:
            continue
        # Yatay ışının kenarla buluştuğu x konumunu hesapla.
        x_intersection = start[0] + (y - start[1]) * (end[0] - start[0]) / (
            end[1] - start[1]
        )
        if x < x_intersection:
            inside = not inside

    return inside


def point_in_polygon(point: Sequence[float], points: Sequence[Sequence[float]]) -> bool:
    """Noktanın çokgen içinde olup olmadığını denetler; sınır içeride sayılır."""
    x, y = _point(point, "kişi noktası")
    return _point_in_prepared_polygon((x, y), prepare_polygon(points))


def person_in_polygon(bbox_xyxy: Sequence[float], points: Sequence[Sequence[float]]) -> bool:
    """Kişi kutusunun alt orta noktasının bölgede olup olmadığını denetler."""
    footpoint = bbox_footpoint(bbox_xyxy)
    return point_in_polygon(footpoint, points)


def count_people_in_polygon(
    boxes_xyxy: Sequence[Sequence[float]], points: Sequence[Sequence[float]]
) -> int:
    """Alt orta noktası bölgede olan kişi kutularının sayısını döndürür."""
    prepared_polygon = prepare_polygon(points)
    count = 0
    for box_xyxy in boxes_xyxy:
        if _point_in_prepared_polygon(bbox_footpoint(box_xyxy), prepared_polygon):
            count += 1
    return count


def build_zone_frame_result(
    frame_data: dict, zone_id: int, prepared_polygon: PreparedPolygon
) -> dict:
    """Bir karedeki kişilerin bölge durumunu ortak sözleşme biçiminde döndürür.

    prepared_polygon, analiz başlamadan önce prepare_polygon ile oluşturulur.
    frame_data, contracts.md içindeki ortak kare verisi biçiminde olmalıdır.
    """
    track_states = []
    person_count = 0

    for track in frame_data["tracks"]:
        footpoint = bbox_footpoint(track["bbox_xyxy"])
        in_zone = _point_in_prepared_polygon(footpoint, prepared_polygon)
        track_states.append({"track_id": track["track_id"], "in_zone": in_zone})
        if in_zone:
            person_count += 1

    return {
        "analysis_id": frame_data["analysis_id"],
        "frame_index": frame_data["frame_index"],
        "timestamp_s": frame_data["timestamp_s"],
        "zone_id": zone_id,
        "track_states": track_states,
        "person_count": person_count,
    }
