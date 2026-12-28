import test from 'node:test'
import assert from 'node:assert/strict'
import { polygonsIntersect, polygonValidationError } from './polygon.js'

test('normal ve içbükey bölge kabul edilir', () => {
  assert.equal(polygonValidationError([[0.2, 0.2], [0.8, 0.2], [0.8, 0.8], [0.2, 0.8]]), null)
  assert.equal(polygonValidationError([[0.1, 0.1], [0.9, 0.1], [0.9, 0.9], [0.5, 0.5], [0.1, 0.9]]), null)
})

test('kesişen ve sıfır alanlı bölge API isteğinden önce reddedilir', () => {
  assert.match(
    polygonValidationError([[0.1, 0.1], [0.9, 0.7], [0.1, 0.9], [0.7, 0.1]]),
    /kesmemelidir/,
  )
  assert.match(polygonValidationError([[0, 0], [0.5, 0.5], [1, 1]]), /alan/)
})

test('yinelenen veya geçersiz köşe reddedilir', () => {
  assert.match(polygonValidationError([[0, 0], [1, 0], [0, 0]]), /tekrarlanmamalıdır/)
  assert.match(polygonValidationError([[0, 0], [1.1, 0], [0, 1]]), /koordinatlar/)
})

test('geçiş alanları birbirinden ayrı olduğunda kabul edilir', () => {
  const start = [[0.1, 0.2], [0.3, 0.2], [0.3, 0.8], [0.1, 0.8]]
  const destination = [[0.6, 0.2], [0.9, 0.2], [0.9, 0.8], [0.6, 0.8]]
  assert.equal(polygonsIntersect(start, destination), false)
})

test('kenarları değen, kesişen veya iç içe geçiş alanları reddedilir', () => {
  const start = [[0.2, 0.2], [0.7, 0.2], [0.7, 0.7], [0.2, 0.7]]
  const touching = [[0.7, 0.4], [0.9, 0.4], [0.9, 0.6], [0.7, 0.6]]
  const crossing = [[0.4, 0.1], [0.6, 0.1], [0.6, 0.9], [0.4, 0.9]]
  const contained = [[0.3, 0.3], [0.5, 0.3], [0.5, 0.5], [0.3, 0.5]]
  assert.equal(polygonsIntersect(start, touching), true)
  assert.equal(polygonsIntersect(start, crossing), true)
  assert.equal(polygonsIntersect(start, contained), true)
})
