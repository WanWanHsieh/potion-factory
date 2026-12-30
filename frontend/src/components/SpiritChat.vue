<script setup lang="ts">
// 咒語書精靈的對話欄。查不到的問題不扣次數。
import { computed, ref } from 'vue'
import { askSpirit } from '../api'
import spirit from '../assets/spirit.webp'
import { MAX_QUESTIONS } from '../case1'
import { game } from '../game'

const examples = ['飛行藥水要用哪些材料？', '為什麼會長出尾巴？']
const question = ref('')
const loading = ref(false)
const error = ref('')
const left = computed(() => MAX_QUESTIONS - game.chat.filter((c) => c.source).length)

async function ask(text: string) {
  const q = text.trim()
  if (!q || loading.value || left.value <= 0) return
  loading.value = true
  error.value = ''
  try {
    const { answer, source } = await askSpirit(q)
    game.chat.push({ question: q, answer, source })
    question.value = ''
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    loading.value = false // 成功或失敗都要讓按鈕恢復
  }
}
</script>

<template>
  <section class="panel lilac spirit">
    <div class="spirit-head">
      <img :src="spirit" alt="捧著咒語書的精靈" width="124">
      <div><h2 class="small">咒語書精靈</h2><p class="muted">今天還能問 {{ left }} 次</p></div>
    </div>

    <div class="chat" aria-live="polite">
      <template v-for="(c, i) in game.chat" :key="i">
        <p class="bubble me">{{ c.question }}</p>
        <div class="bubble">{{ c.answer }}<small v-if="c.source">出處：{{ c.source }}</small></div>
      </template>
      <template v-if="!game.chat.length">
        <p>我只知道咒語書上寫的事。你可以問：</p>
        <button v-for="e in examples" :key="e" class="btn white small" @click="ask(e)">{{ e }}</button>
      </template>
    </div>
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <!-- @submit.prevent 會擋掉表單預設的重新整理 -->
    <form class="push" @submit.prevent="ask(question)">
      <label for="ask">問精靈一個問題</label>
      <input id="ask" v-model="question" maxlength="200" :disabled="left <= 0" placeholder="例如：材料怎麼保存？">
      <button class="btn lilac" :disabled="loading || left <= 0">{{ left > 0 ? '送出問題' : '精靈累了，明天再問' }}</button>
    </form>
  </section>
</template>
