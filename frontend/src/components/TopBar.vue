<script setup lang="ts">
import logo from '../assets/logo.webp'
import { game, goTo } from '../game'

// 第 1 關的三個步驟，只有在第 1 關才顯示
const steps = [
  { id: 'office', name: '廠長室' },
  { id: 'investigate', name: '調查桌' },
  { id: 'recall', name: '召回令' },
]
</script>

<template>
  <header class="topbar">
    <img :src="logo" alt="" width="29">
    <span class="brand">魔法藥水工廠</span>
    <ol v-if="game.screen === 'ending' || steps.some((s) => s.id === game.screen)" class="steps">
      <li v-for="s in steps" :key="s.id" :class="{ on: s.id === game.screen }"
          :aria-current="s.id === game.screen ? 'step' : undefined">{{ s.name }}</li>
    </ol>
    <span class="muted topbar-date">1 月 8 日 上午 11:00</span>
    <button v-if="game.screen !== 'home'" class="btn lilac small" @click="goTo('home')">選關</button>
  </header>
</template>
