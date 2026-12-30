<script setup lang="ts">
// 選關畫面。三關都可以直接玩，不用照順序。
import factory from '../assets/factory.webp'
import flyer from '../assets/flyer.webp'
import CauldronArt from '../components/CauldronArt.vue'
import { enterLevel, game, progressOf } from '../game'
import { LEVELS } from '../levels'

const BUTTON = { new: '開始', playing: '繼續', done: '再玩一次' }
</script>

<template>
  <main class="layout home">
    <div class="home-intro">
      <h1>今天要處理哪一件事？</h1>
      <p>三關都可以直接玩。第一次玩，建議從第 2 關或第 3 關開始，比較簡單。</p>
    </div>
    <section v-for="l in LEVELS" :key="l.id" class="panel level">
      <CauldronArt v-if="l.id === 2" class="level-art" exploded />
      <img v-else class="level-art" :src="l.id === 1 ? flyer : factory" alt="">
      <div class="row">
        <span class="chip mes">{{ l.concept }}</span>
        <span v-if="game.solved.includes(l.id)" class="chip solved">已過關</span>
      </div>
      <h2>第 {{ l.id }} 關：{{ l.title }}</h2>
      <p>{{ l.story }}</p>
      <button class="btn coral" :aria-label="`${BUTTON[progressOf(l.id)]}第 ${l.id} 關`" @click="enterLevel(l.id)">
        {{ BUTTON[progressOf(l.id)] }}
      </button>
    </section>
  </main>
</template>
