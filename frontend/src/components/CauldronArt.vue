<script setup lang="ts">
// 用 SVG 畫的大釜。exploded 是爆炸後的樣子，否則是修好的樣子。
defineProps<{ exploded: boolean }>()
</script>

<template>
  <svg viewBox="0 0 260 200" role="img" :aria-label="exploded ? '冒著黑煙、裂開的大釜' : '修好的大釜，正在冒泡泡'">
    <defs>
      <linearGradient id="pot" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#9a86c9" /><stop offset="1" stop-color="#5f4d8f" />
      </linearGradient>
      <linearGradient id="soup" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" :stop-color="exploded ? '#ffcf8a' : '#c9f5da'" />
        <stop offset="1" :stop-color="exploded ? '#ef7f5f' : '#7fd3a4'" />
      </linearGradient>
    </defs>
    <ellipse cx="130" cy="184" rx="86" ry="10" fill="#47373f" opacity=".16" />

    <g v-if="exploded">
      <path d="M130 84 98 46l-4 26-34-22 10 32-30 2 34 20h112l34-20-30-2 10-32-34 22-4-26z" fill="#ffb469" />
      <path d="M130 90 110 62l-4 20-22-10 8 24h76l8-24-22 10-4-20z" fill="#fff0b8" />
      <g fill="#7d6f80">
        <circle cx="86" cy="42" r="20" /><circle cx="116" cy="28" r="24" />
        <circle cx="150" cy="32" r="22" /><circle cx="178" cy="48" r="17" />
      </g>
      <g fill="#a294a6"><circle cx="110" cy="22" r="11" /><circle cx="146" cy="25" r="9" /></g>
    </g>
    <g v-else fill="#c9f5da" stroke="#7fd3a4" stroke-width="3">
      <circle cx="106" cy="62" r="10" /><circle cx="140" cy="40" r="14" /><circle cx="164" cy="68" r="8" />
    </g>

    <path d="M88 168l-10 18M172 168l10 18" stroke="#5f4d8f" stroke-width="12" stroke-linecap="round" />
    <path d="M56 104c-8 48 22 76 74 76s82-28 74-76z" fill="url(#pot)" />
    <ellipse cx="130" cy="104" rx="82" ry="18" fill="#7e69b1" />
    <ellipse cx="130" cy="103" rx="68" ry="12" fill="url(#soup)" />
    <path d="M72 124c0 18 8 30 20 38" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".35" />

    <g fill="#2f2440">
      <template v-if="exploded">
        <path d="M100 132l12 12m0-12-12 12M148 132l12 12m0-12-12 12" stroke="#2f2440" stroke-width="5" stroke-linecap="round" />
        <path d="M118 162q6-8 12 0t12 0" fill="none" stroke="#2f2440" stroke-width="4" stroke-linecap="round" />
        <path d="M186 118l-12 14 10 8-12 18" fill="none" stroke="#2f2440" stroke-width="4" stroke-linejoin="round" />
      </template>
      <template v-else>
        <circle cx="106" cy="138" r="6" /><circle cx="154" cy="138" r="6" />
        <path d="M118 150q12 14 24 0" fill="none" stroke="#2f2440" stroke-width="4" stroke-linecap="round" />
      </template>
    </g>
    <g fill="#ff9d8a" opacity=".7"><ellipse cx="90" cy="152" rx="9" ry="5" /><ellipse cx="170" cy="152" rx="9" ry="5" /></g>
  </svg>
</template>
