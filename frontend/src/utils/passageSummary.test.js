import test from 'node:test'
import assert from 'node:assert/strict'
import { formatPassageSummary } from './passageSummary.js'

test('geçiş özeti boşsa metin üretilmez', () => {
  assert.equal(formatPassageSummary(null), '')
  assert.equal(formatPassageSummary(undefined), '')
})

test('normal ve sıfır geçiş özeti biçimlendirilir', () => {
  assert.equal(
    formatPassageSummary({ completed_count: 3, returned_count: 1, uncertain_count: 2, is_partial: false }),
    'Tamamlanan: 3 · Geri dönen: 1 · Belirsiz: 2',
  )
  assert.equal(
    formatPassageSummary({ completed_count: 0, returned_count: 0, uncertain_count: 0, is_partial: false }),
    'Tamamlanan: 0 · Geri dönen: 0 · Belirsiz: 0',
  )
})

test('kısmi sonuç etiketi eklenir', () => {
  assert.equal(
    formatPassageSummary({ completed_count: 1, returned_count: 0, uncertain_count: 1, is_partial: true }),
    'Tamamlanan: 1 · Geri dönen: 0 · Belirsiz: 1 · Kısmi sonuç',
  )
})
