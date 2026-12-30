<script setup lang="ts">
// 畫面 4：結局。後端回傳的 result 決定顯示哪一種。
import { computed } from 'vue'
import excess from '../assets/excess.webp'
import missed from '../assets/missed.webp'
import perfect from '../assets/perfect.webp'
import { game, goTo, restart } from '../game'
import type { CaseResult } from '../types'

interface Ending {
  image: string
  sky: string
  title: string
  text: string
}

const endings: Record<CaseResult['result'], Ending> = {
  perfect: {
    image: perfect, sky: '#a5dfa0', title: '尾巴消失了',
    text: '你找到了源頭，也把有問題的藥水全部收回來。掃帚快遞寄來感謝信，還附上三個新花瓶。',
  },
  missed: {
    image: missed, sky: '#7f8cd6', title: '隔天又有人長出尾巴',
    text: '還有材料、藥水或熬製單沒有處理。先別急著道歉，回去看看哪裡漏了。',
  },
  excess: {
    image: excess, sky: '#f2d3a4', title: '客人平安，倉庫爆滿',
    text: '有問題的藥水都收回來了，但沒問題的也一起退貨。工廠這個月只能吃四葉草沙拉。',
  },
}
// 送出召回令之後才會進到這個畫面，所以 result 一定有值。! 就是告訴 TypeScript 這件事。
const ending = computed(() => endings[game.result!.result])
const stats = computed(() => {
  const { summary: s, missed_count, extra_count } = game.result!
  return s
    ? [['影響範圍', `${s.bottles_total} 瓶`], ['向客戶召回', `${s.bottles_shipped} 瓶`], ['扣住庫存', `${s.bottles_in_stock} 瓶`]]
    : [['遺漏', `${missed_count} 項`], ['多選', `${extra_count} 項`]]
})
</script>

<template>
  <main class="ending" :style="{ background: ending.sky }">
    <img class="ending-image" :src="ending.image" alt="">
    <section class="panel ending-card">
      <div class="ending-text"><h1>{{ ending.title }}</h1><p>{{ ending.text }}</p></div>
      <div class="ending-side">
        <dl class="row"><div v-for="[label, value] in stats" :key="label" class="well"><dt>{{ label }}</dt><dd>{{ value }}</dd></div></dl>
        <div class="row">
          <button v-if="game.result!.result !== 'perfect'" class="btn coral" @click="goTo('recall')">重新決定</button>
          <button class="btn lilac" @click="restart(1)">再玩一次</button>
          <button class="btn white" @click="goTo('home')">回選關</button>
        </div>
      </div>
    </section>
  </main>
</template>
