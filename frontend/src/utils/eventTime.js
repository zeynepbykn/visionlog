export function getEvidenceTime(event) {
  const time = event.evidence_timestamp_s ?? event.started_at_s
  return typeof time === 'number' && Number.isFinite(time) && time >= 0 ? time : null
}

export function formatVideoClock(seconds) {
  const total = Math.floor(seconds)
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor(total / 60) % 60
  const remainder = String(total % 60).padStart(2, '0')
  const middle = String(minutes).padStart(2, '0')
  return hours ? `${hours}:${middle}:${remainder}` : `${middle}:${remainder}`
}
