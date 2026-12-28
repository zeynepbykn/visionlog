const EPSILON = 1e-12

function orientation(a, b, c) {
  return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
}

function pointOnSegment(point, start, end) {
  if (Math.abs(orientation(start, end, point)) >= EPSILON) return false
  return (
    Math.min(start[0], end[0]) <= point[0] && point[0] <= Math.max(start[0], end[0]) &&
    Math.min(start[1], end[1]) <= point[1] && point[1] <= Math.max(start[1], end[1])
  )
}

function segmentsIntersect(a, b, c, d) {
  const cSide = orientation(a, b, c)
  const dSide = orientation(a, b, d)
  const aSide = orientation(c, d, a)
  const bSide = orientation(c, d, b)
  const opposite = (x, y) => (x > EPSILON && y < -EPSILON) || (x < -EPSILON && y > EPSILON)

  return (
    (opposite(cSide, dSide) && opposite(aSide, bSide)) ||
    pointOnSegment(c, a, b) || pointOnSegment(d, a, b) ||
    pointOnSegment(a, c, d) || pointOnSegment(b, c, d)
  )
}

function pointInPolygon(point, points) {
  const [x, y] = point
  let inside = false
  for (let index = 0; index < points.length; index += 1) {
    const start = points[index]
    const end = points[(index + 1) % points.length]
    if (pointOnSegment(point, start, end)) return true
    if ((start[1] > y) !== (end[1] > y)) {
      const crossingX = start[0] + (y - start[1]) * (end[0] - start[0]) / (end[1] - start[1])
      if (x < crossingX) inside = !inside
    }
  }
  return inside
}

// Girdiler polygonValidationError ile ayrı ayrı doğrulanmış olmalıdır.
export function polygonsIntersect(first, second) {
  if (pointInPolygon(first[0], second) || pointInPolygon(second[0], first)) return true

  return first.some((a, i) => second.some((c, j) =>
    segmentsIntersect(a, first[(i + 1) % first.length], c, second[(j + 1) % second.length]),
  ))
}

// Arayüzde erken uyarı verir; API aynı kuralları sunucuda da doğrulamalıdır.
export function polygonValidationError(points) {
  if (!Array.isArray(points) || points.length < 3) {
    return 'Bölge için en az üç farklı köşe seçin.'
  }

  const seen = new Set()
  for (const point of points) {
    if (
      !Array.isArray(point) || point.length !== 2 ||
      point.some(value => typeof value !== 'number' || !Number.isFinite(value) || value < 0 || value > 1)
    ) {
      return 'Bölge köşeleri 0 ile 1 arasında geçerli koordinatlar olmalıdır.'
    }
    const key = `${point[0]},${point[1]}`
    if (seen.has(key)) return 'Bölge köşeleri tekrarlanmamalıdır.'
    seen.add(key)
  }

  let twiceArea = 0
  for (let index = 0; index < points.length; index += 1) {
    const current = points[index]
    const next = points[(index + 1) % points.length]
    twiceArea += current[0] * next[1] - next[0] * current[1]
  }
  if (Math.abs(twiceArea) < EPSILON) return 'Bölge sıfırdan büyük bir alan kaplamalıdır.'

  for (let first = 0; first < points.length; first += 1) {
    const a = points[first]
    const b = points[(first + 1) % points.length]
    for (let second = first + 1; second < points.length; second += 1) {
      if (second === first + 1 || (first === 0 && second === points.length - 1)) continue
      const c = points[second]
      const d = points[(second + 1) % points.length]
      if (segmentsIntersect(a, b, c, d)) {
        return 'Bölgenin kenarları birbirini kesmemelidir.'
      }
    }
  }

  return null
}
