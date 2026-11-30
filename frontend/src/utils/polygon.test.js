import test from 'node:test'
import assert from 'node:assert/strict'
import { polygonValidationError } from './polygon.js'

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
