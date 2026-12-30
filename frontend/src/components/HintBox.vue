<script setup lang="ts">
// 三段提示：看哪裡、怎麼想、答案和原因。每按一次才向後端要下一段。
import { computed, ref } from 'vue'
import { getHint } from '../api'
import { game } from '../game'
import type { LevelId } from '../levels'

const props = defineProps<{ level: LevelId }>()

const NAMES = ['看哪裡', '怎麼想', '答案和原因']
const loading = ref(false)
const error = ref('')
const hints = computed(() => game.hints[props.level])
const buttonText = computed(() => ['給我提示', '再給我一個提示', '直接看答案'][hints.value.length])

async function next() {
  loading.value = true
  error.value = ''
  try {
    const hint = await getHint(props.level, hints.value.length + 1)
    // 等待時換過畫面，可能會拿到同一段兩次，所以只收「剛好是下一段」的
    if (hint.step === hints.value.length + 1) game.hints[props.level].push(hint)
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="hints">
    <ol v-if="hints.length">
      <li v-for="h in hints" :key="h.step" class="card hint">
        <strong>提示 {{ h.step }}：{{ NAMES[h.step - 1] }}</strong>
        <p>{{ h.text }}</p>
      </li>
    </ol>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <!-- 三段都看完，按鈕就不見 -->
    <button v-if="buttonText" class="btn lilac small" :disabled="loading" @click="next">{{ buttonText }}</button>
  </div>
</template>
