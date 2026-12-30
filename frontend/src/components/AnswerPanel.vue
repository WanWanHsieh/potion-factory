<script setup lang="ts">
// 第 2、3 關共用：送出答案，顯示對錯。全對時再顯示這一關學到什麼。
import { computed, nextTick, ref, watch } from 'vue'
import { submitLevel } from '../api'
import { game, goTo, markSolved, restart } from '../game'
import { INTERVIEW_TITLE } from '../labels'
import type { MixupAnswer, PlanningAnswer } from '../types'

const props = defineProps<{ level: 2 | 3; answer: MixupAnswer | PlanningAnswer }>()

const panel = ref<HTMLElement | null>(null)
const sending = ref(false)
const error = ref('')
const result = computed(() => game.results[props.level])
const ready = computed(() => Object.values(props.answer).every(Boolean)) // 兩個都選了才能送出

// 改了答案，上一次的對錯就不算數。deep 代表連物件裡面的欄位也要注意。
watch(() => props.answer, () => { game.results[props.level] = null }, { deep: true })

async function send() {
  sending.value = true
  error.value = ''
  const sent = { ...props.answer } // 記下送出的是哪個答案
  try {
    const data = await submitLevel(props.level, sent)
    // 等待時又改了選擇，這次的對錯就不能用
    if (JSON.stringify(sent) !== JSON.stringify(props.answer)) return
    game.results[props.level] = data
    if (data.correct) markSolved(props.level)
    await nextTick() // 等畫面更新完再捲動，才捲得到新出現的內容
    panel.value?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <section ref="panel" class="panel lilac verdict" aria-live="polite">
    <template v-if="result">
      <h2>{{ result.correct ? '過關了！' : '還差一點' }}</h2>
      <ul>
        <li v-for="text in result.feedback" :key="text" class="well">{{ text }}</li>
      </ul>
      <p v-if="!result.correct">改一改再送出，或按上面的提示。</p>
    </template>

    <template v-if="result?.lesson">
      <div class="lesson">
        <div class="card"><h3>為什麼</h3><p>{{ result.lesson.reason }}</p></div>
        <div class="card"><h3>MES 怎麼做</h3><p>{{ result.lesson.mes }}</p></div>
        <div class="card"><h3>{{ INTERVIEW_TITLE }}</h3><p>{{ result.lesson.interview }}</p></div>
      </div>
      <div class="row">
        <button class="btn coral" @click="goTo('home')">回選關</button>
        <button class="btn white" @click="restart(level)">再玩一次</button>
      </div>
    </template>

    <template v-else>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <p v-if="!ready" class="muted">兩個都選好，才能送出。</p>
      <button class="btn coral" :disabled="!ready || sending" @click="send">送出答案</button>
    </template>
  </section>
</template>
