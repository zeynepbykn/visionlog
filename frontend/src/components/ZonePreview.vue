<script setup>
import { useId } from 'vue'

defineProps({
  step: { type: Number, required: true },
  compact: Boolean,
})

const sceneId = useId()
</script>

<template>
  <figure class="demo" aria-label="Örnek depo görüntüsü">
    <figcaption v-if="!compact"><img width="95" src="/visionlog.svg" alt="VisionLog"><span>Depo A &nbsp; / &nbsp; Kamera 02</span>Örnek</figcaption>
    <svg :viewBox="compact ? '170 60 430 235' : '0 0 740 330'" role="img" aria-label="Depo rafları arasında işaretlenmiş bir yükleme alanı">
      <defs>
        <linearGradient :id="sceneId + '-floor'" x2=".4" y2="1">
          <stop stop-color="#93a5b9"/><stop offset="1" stop-color="#e4e8e9"/>
        </linearGradient>
        <pattern :id="sceneId + '-grid'" width="112" height="60" patternUnits="userSpaceOnUse" patternTransform="skewX(-27)">
          <path d="M112 0H0V60" fill="none" stroke="#66768b" opacity=".48"/>
        </pattern>
        <g :id="sceneId + '-box'">
          <path d="M0 12L20 0H80L60 12" fill="#ffe1ac"/>
          <path d="M0 12H60V53H0Z" fill="#d6a56e"/>
          <path d="M60 12L80 0V41L60 53" fill="#976238"/>
          <path d="M25 12L45 0H55L35 12V29H25Z" fill="#f5cd92"/>
          <path d="M5 39H22V48H5Z" fill="#fff6df"/>
        </g>
        <g :id="sceneId + '-shelf'">
          <path d="M0 0H272V240H0Z" fill="#22384b"/>
          <g v-for="y in [0,79,158]" :key="y" :transform="'translate(0 '+y+')'">
            <use v-for="x in [8,93,178]" :key="x" :href="'#' + sceneId + '-box'" :x="x" y="10"/>
            <path d="M0 69H272" stroke="#f18c3f" stroke-width="10"/>
          </g>
          <path d="M0 0V246M270 0V246" stroke="#325b82" stroke-width="12"/>
        </g>
        <g :id="sceneId + '-person'">
          <ellipse cy="46" cx="7" rx="25" ry="6" fill="#172d4a" opacity=".23"/>
          <path d="M-8 1L-14 40M8 1L15 47M-12 -17L-23 14M12 -17L22 10" stroke="#233653" stroke-width="12" stroke-linecap="round"/>
          <path d="M-16 -21Q0 -32 16 -21L14 12H-14Z" fill="#ffad2c"/>
          <path d="M-15 1H15M-15 -6H15" stroke="#ffffe7" stroke-width="4"/>
          <circle cy="-35" r="13" fill="#5c4039"/>
          <path d="M-16 -35Q-12 -59 10 -46L17 -35Z" fill="#ffe054"/>
        </g>
      </defs>
      <rect width="740" height="330" :fill="`url(#${sceneId}-floor)`"/>
      <rect width="740" height="330" :fill="`url(#${sceneId}-grid)`"/>
      <path d="M0 0H740V48H0Z" fill="#425268"/>
      <path d="M270 0H483V47H270Z" fill="#8998a7"/>
      <path d="M140 330L304 49H464L629 330" stroke="#ffe19b" stroke-width="6" fill="none"/>
      <use :href="'#' + sceneId + '-shelf'" x="-65" y="-110"/><use :href="'#' + sceneId + '-shelf'" x="537" y="-88"/>
      <use :href="'#' + sceneId + '-shelf'" x="-182" y="169"/><use :href="'#' + sceneId + '-box'" x="560" y="173"/>
      <use :href="'#' + sceneId + '-box'" x="627" y="203"/><use :href="'#' + sceneId + '-box'" x="640" y="146"/>
      <g v-if="step > 0" class="scene-layer">
        <path d="M311 112H465L553 279H216Z" style="stroke: var(--accent); fill: var(--accent)" fill-opacity=".22" stroke-width="3"/>
        <path d="M311 112H465L553 279H216Z" fill="none" stroke="white" stroke-width="6" stroke-dasharray="1 153 1 188 1 336 1 500"/>
        <rect x="311" y="87" width="124" height="25" style="fill: var(--accent)"/>
        <text x="322" y="104" fill="white" font-size="14">Yükleme alanı</text>
      </g>
      <use :href="'#' + sceneId + '-person'" x="382" y="194"/><use :href="'#' + sceneId + '-person'" x="161" y="219"/>
      <g v-if="step >= 2" class="scene-layer" stroke-width="3" fill="none">
        <rect x="348" y="139" width="68" height="114" stroke="#cd2538"/>
        <rect x="127" y="164" width="68" height="114" stroke="#00865a"/>
      </g>
      <g v-if="step === 3 && !compact" class="scene-layer">
        <rect x="20" y="18" width="245" height="36" style="fill: var(--navy)"/>
        <text x="34" y="41" fill="white" font-size="16">00:14:32 · Yasak bölgeye giriş</text>
      </g>
    </svg>
    <div v-if="!compact" class="timeline" aria-label="Örnek video zamanı">
      <time>{{ step < 3 ? '00:14:31' : '00:14:32' }}</time>
      <i></i>
      <time>00:28:10</time>
    </div>
  </figure>
</template>
