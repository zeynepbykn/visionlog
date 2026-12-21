<script setup>
import { computed, ref, useId } from 'vue'
import { ruleLabels } from '../utils/ruleLabels.js'
import { formatVideoClock, getEvidenceTime } from '../utils/eventTime.js'

const props = defineProps({
  events: { type: Array, required: true },
  duration: { type: Number, required: true },
  currentTime: { type: Number, default: 0 },
  selectedEventId: { type: [Number, String], default: null },
})

const emit = defineEmits(['inspect-event'])
const headingId = useId()
const clusterId = useId()
const openBucket = ref(null)
const divisions = 12

const buckets = computed(() => {
  const groups = new Map()
  // Aynı noktaya yakın olaylar tek işarette toplanır. Her olay ayrı seçilebilir.
  for (const event of props.events) {
    const time = getEvidenceTime(event)
    if (time === null || time > props.duration) continue
    const index = Math.round(time / props.duration * divisions)
    if (!groups.has(index)) groups.set(index, [])
    groups.get(index).push(event)
  }
  return [...groups.entries()].sort(([a], [b]) => a - b)
})
const openEvents = computed(() => buckets.value.find(([index]) => index === openBucket.value)?.[1] ?? [])
const progress = computed(() => Math.min(100, Math.max(0, props.currentTime / props.duration * 100)))

function label(event) {
  const type = ruleLabels[event.event_type] || event.event_type
  const time = getEvidenceTime(event)
  return `${type} · ${time.toFixed(2)} sn`
}

function select(event) {
  emit('inspect-event', event)
}

function activate(index, members) {
  if (members.length === 1) {
    openBucket.value = null
    select(members[0])
  } else {
    openBucket.value = openBucket.value === index ? null : index
  }
}
</script>

<template>
  <div class="event-timeline" role="region" :aria-labelledby="headingId">
    <div class="timeline-heading">
      <h3 :id="headingId">Olay zaman çizelgesi</h3>
      <span>{{ formatVideoClock(currentTime) }} / {{ formatVideoClock(duration) }}</span>
    </div>
    <div class="event-rail">
      <div class="rail-track" aria-hidden="true">
        <span class="rail-progress" :style="{ width: progress + '%' }"></span>
      </div>
      <button v-for="[index, members] in buckets" :key="index" type="button" class="event-marker"
        :class="{ 'marker-selected': members.some(event => event.id === selectedEventId) }"
        :data-type="members.length === 1 ? members[0].event_type : 'group'"
        :style="{ left: index / divisions * 100 + '%' }"
        :title="members.length === 1 ? label(members[0]) : members.length + ' yakın olay'"
        :aria-label="members.length === 1 ? label(members[0]) : members.length + ' yakın olay'"
        :aria-expanded="members.length > 1 ? openBucket === index : undefined"
        :aria-controls="members.length > 1 && openBucket === index ? clusterId : undefined"
        @click="activate(index, members)">
        <span v-if="members.length > 1">{{ members.length }}</span>
      </button>
    </div>
    <p v-if="buckets.length === 0" class="rail-hint">Zaman çizelgesinde henüz olay yok.</p>
    <p v-else class="rail-hint">Kanıt anına gitmek için bir olay işareti seçin.</p>
    <ul v-if="openEvents.length > 1" :id="clusterId" class="event-cluster">
      <li v-for="event in openEvents" :key="event.id">
        <button type="button" class="btn outline" @click="select(event)">{{ label(event) }}</button>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.event-timeline { margin: 0 0 16px; padding: 14px 16px 10px; border: 1px solid var(--line); border-radius: 6px; background: var(--tint); }
.timeline-heading { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; justify-content: space-between; }
.timeline-heading h3 { font-size: 1rem; }
.timeline-heading span { font-variant-numeric: tabular-nums; color: var(--muted); font-size: .85rem; }
.event-rail { position: relative; margin-inline: 10px; height: 30px; margin-top: 8px; }
.rail-track { position: absolute; inset: 13px 0 auto; height: 4px; background: var(--line); border-radius: 4px; overflow: hidden; }
.rail-progress { display: block; height: 100%; background: var(--accent); }
button.event-marker:not(:disabled) {
  position: absolute; top: 4px; transform: translateX(-50%); display: grid; place-content: center;
  min-width: 20px; height: 22px; padding: 0 3px; border: 2px solid white; border-radius: 20px;
  color: white; background: var(--accent-dark); font-size: .68rem; line-height: 1;
}
button.event-marker[data-type="restricted_entry"]:not(:disabled) { background: #b63149; }
button.event-marker[data-type="capacity_exceeded"]:not(:disabled) { background: #a65706; }
button.event-marker.marker-selected:not(:disabled) { box-shadow: 0 0 0 2px var(--navy); }
.rail-hint { margin: 0; font-size: .85rem; }
.event-cluster { display: flex; flex-wrap: wrap; gap: 8px; padding: 0; list-style: none; margin: 10px 0 2px; }
.event-cluster button { font-size: .83rem; padding: 6px 10px; }
</style>
