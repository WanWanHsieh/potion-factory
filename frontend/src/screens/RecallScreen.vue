<script setup lang="ts">
// 畫面 3：召回令。勾選的內容直接存在 game.answer，格式和 API 一樣，可以直接送出。
import { computed, ref } from 'vue'
import { submitAnswer } from '../api'
import stamp from '../assets/stamp.webp'
import { CASE_ID, INGREDIENT_ICONS, RECALL_POTIONS, RECALL_WORK_ORDERS } from '../case1'
import ClueBook from '../components/ClueBook.vue'
import GuideCard from '../components/GuideCard.vue'
import { game, goTo, markSolved } from '../game'

const sending = ref(false)
const error = ref('')
const count = computed(() => game.answer.potion_lots.length + game.answer.stop_work_orders.length)
const materials = computed(() =>
  (game.workOrder?.materials ?? []).flatMap((m) =>
    m.lots.map((lot) => ({ id: lot.lot_no, name: m.ingredient_name, icon: INGREDIENT_ICONS[m.ingredient_code] })),
  ),
)

async function send() {
  sending.value = true
  error.value = ''
  try {
    game.result = await submitAnswer(CASE_ID, game.answer)
    if (game.result.result === 'perfect') markSolved(CASE_ID)
    if (game.screen === 'recall') goTo('ending') // 等待時已經離開的話，就不把人拉回來
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <main class="layout wide-gap">
    <GuideCard />
    <ClueBook />
    <div class="paper recall">
      <div class="paper-front">
        <div class="recall-head"><h1>召回令</h1><p>少選會讓客人受害，多選會讓工廠賠錢。</p></div>

        <!-- v-model 綁到陣列時，勾選會自動加入，取消會自動移除 -->
        <fieldset>
          <legend>封印哪一批材料？</legend>
          <label v-for="m in materials" :key="m.id" class="card option">
            <input v-model="game.answer.quarantine_lot" type="radio" name="lot" :value="m.id">
            <span><strong>{{ m.id }}</strong><small>{{ m.name }}</small></span><img :src="m.icon" alt="">
          </label>
        </fieldset>
        <fieldset>
          <legend>召回或扣住哪些藥水？</legend>
          <label v-for="p in RECALL_POTIONS" :key="p.id" class="card option">
            <input v-model="game.answer.potion_lots" type="checkbox" :value="p.id">
            <span><strong>{{ p.id }}</strong> {{ p.info }}<small>{{ p.where }}</small></span>
          </label>
        </fieldset>
        <fieldset>
          <legend>停止哪些熬製中的單？</legend>
          <label v-for="w in RECALL_WORK_ORDERS" :key="w.id" class="card option">
            <input v-model="game.answer.stop_work_orders" type="checkbox" :value="w.id">
            <span><strong>{{ w.id }}</strong> {{ w.info }}<small>{{ w.where }}</small></span>
          </label>
        </fieldset>
      </div>
    </div>

    <aside class="panel lilac seal">
      <h2>蓋章後就會送出</h2>
      <p class="well between"><span>封印材料</span><strong>{{ game.answer.quarantine_lot ? 1 : 0 }} 批</strong></p>
      <p class="well between"><span>藥水與熬製單</span><strong>{{ count }} 項</strong></p>
      <img :src="stamp" alt="廠長印章">
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <p v-if="!game.answer.quarantine_lot" class="muted">先選一批要封印的材料，才能蓋章。</p>
      <button class="btn coral" :disabled="!game.answer.quarantine_lot || sending" @click="send">蓋章送出</button>
      <button class="btn lilac" @click="goTo('investigate')">回調查桌</button>
    </aside>
  </main>
</template>
