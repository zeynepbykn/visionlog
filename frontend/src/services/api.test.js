import test from 'node:test'
import assert from 'node:assert/strict'
import { createZone, getAnalysis, startAnalysis, uploadVideo } from './api.js'
import { fetchAnalysisFrames } from './eventsApi.js'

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

test('analiz başlatma ve durum sorgusu ortak API biçimini kullanır', async () => {
  const originalFetch = globalThis.fetch
  const requests = []
  globalThis.fetch = async (url, options) => {
    requests.push([url, options])
    return new Response(JSON.stringify({ id: 12, video_id: 5, status: 'queued' }), { status: 201 })
  }

  try {
    assert.equal((await startAnalysis(5)).status, 'queued')
    assert.equal((await getAnalysis(12)).id, 12)
    assert.equal(requests[0][0], '/api/analyses')
    assert.equal(requests[0][1].method, 'POST')
    assert.deepEqual(JSON.parse(requests[0][1].body), { video_id: 5 })
    assert.equal(requests[1][0], '/api/analyses/12')
  } finally {
    globalThis.fetch = originalFetch
  }
})

test('sırada kalan analiz yeni başlatmayı engellerse worker uyarısı verir', async () => {
  const originalFetch = globalThis.fetch
  globalThis.fetch = async () => new Response(JSON.stringify({ detail: 'Aktif analiz var' }), { status: 409 })
  try {
    await assert.rejects(startAnalysis(5), /Worker terminalinin açık/)
  } finally {
    globalThis.fetch = originalFetch
  }
})

test('analizli video kareleri zaman ve kutularla alınır', async () => {
  const originalFetch = globalThis.fetch
  const frames = [{ frame_index: 0, timestamp_s: 0, detections: [{ track_id: 2, in_zone: true }] }]
  globalThis.fetch = async url => {
    assert.equal(url, '/api/analyses/12/frames')
    return new Response(JSON.stringify(frames), { status: 200 })
  }
  try {
    assert.deepEqual(await fetchAnalysisFrames(12), frames)
  } finally {
    globalThis.fetch = originalFetch
  }
})

test('analiz sürerken yalnızca yeni kareler istenir', async () => {
  const originalFetch = globalThis.fetch
  globalThis.fetch = async url => {
    assert.equal(url, '/api/analyses/12/frames?after_frame_index=9')
    return new Response(JSON.stringify([{ frame_index: 10, timestamp_s: 0.4, detections: [] }]))
  }
  try {
    assert.equal((await fetchAnalysisFrames(12, 9))[0].frame_index, 10)
  } finally {
    globalThis.fetch = originalFetch
  }
})
