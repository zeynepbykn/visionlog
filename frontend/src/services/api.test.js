import test from 'node:test'
import assert from 'node:assert/strict'
import { createZone, uploadVideo } from './api.js'

test('video yükleme API sözleşmesindeki file alanını kullanır', async () => {
  const originalFetch = globalThis.fetch
  const file = new File(['video'], 'ornek.mp4', { type: 'video/mp4' })
  globalThis.fetch = async (url, options) => {
    assert.equal(url, '/api/videos')
    assert.equal(options.method, 'POST')
    assert.equal(options.body.get('file').name, 'ornek.mp4')
    return new Response(JSON.stringify({ id: 5 }), { status: 201 })
  }

  try {
    assert.deepEqual(await uploadVideo(file), { id: 5 })
  } finally {
    globalThis.fetch = originalFetch
  }
})

test('bölge kaydı video kimliği, ad ve normalize köşeleri gönderir', async () => {
  const originalFetch = globalThis.fetch
  const points = [[0.2, 0.2], [0.8, 0.2], [0.8, 0.8]]
  globalThis.fetch = async (url, options) => {
    assert.equal(url, '/api/videos/5/zones')
    assert.equal(options.method, 'POST')
    assert.equal(options.headers['Content-Type'], 'application/json')
    assert.deepEqual(JSON.parse(options.body), { name: 'Yasak alan', points })
    return new Response(JSON.stringify({ id: 7 }), { status: 201 })
  }

  try {
    assert.deepEqual(await createZone(5, 'Yasak alan', points), { id: 7 })
  } finally {
    globalThis.fetch = originalFetch
  }
})
