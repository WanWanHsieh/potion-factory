<script setup lang="ts">
// 第 3 關：今天先做哪一張。先找出缺料的單，再從剩下的單選到期日最早的。
import { computed, onMounted, ref } from 'vue'
import { getWaitingOrders } from '../api'
import { TODAY } from '../case1'
import AnswerPanel from '../components/AnswerPanel.vue'
import CauldronArt from '../components/CauldronArt.vue'
import GuideCard from '../components/GuideCard.vue'
import { game } from '../game'
import { qtyText } from '../labels'
import type { PlanningAnswer, WaitingOrder } from '../types'

const orders = ref<WaitingOrder[]>([])
const error = ref('')

onMounted(async () => {
  try {
    orders.value = await getWaitingOrders()
  } catch (e) {
    error.value = (e as Error).message
  }
})

const passed = computed(() => game.results[3]?.correct ?? false)

// 同一張單不能又缺料又先做，所以選了其中一個，就取消另一個
function choose(field: keyof PlanningAnswer, woNo: string) {
  const other = field === 'shortage_wo' ? 'first_wo' : 'shortage_wo'
  if (game.planning[other] === woNo) game.planning[other] = ''
  game.planning[field] = woNo
}

// '2027-01-06' 變成「1 月 6 日」
function dateText(date: string) {
  const [, month, day] = date.split('-').map(Number)
  return `${month} 月 ${day} 日`
}
</script>

<template>
  <main class="layout">
    <GuideCard />
    <section class="panel scene">
      <CauldronArt class="scene-art" :exploded="false" />
      <div class="scene-text">
        <h1>大釜只有一座有空</h1>
        <p>今天是 {{ dateText(TODAY) }}。2 號大釜修好了，但一次只能熬一張單。</p>
        <p class="well">王城醫院：「我們的治療藥水快用完了，拜託先做 WO-012！」</p>
      </div>
    </section>
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <template v-if="orders.length">
      <section v-for="o in orders" :key="o.wo_no" class="panel order"
               :class="{ picked: [game.planning.shortage_wo, game.planning.first_wo].includes(o.wo_no) }">
        <div>
          <div class="between"><h2>{{ o.wo_no }}</h2><span>{{ o.potion_name }} {{ o.planned_qty }} 瓶</span></div>
          <!-- 日期是 YYYY-MM-DD，用文字比大小就等於比先後 -->
          <p>{{ dateText(o.due_date) }}到期 <span v-if="o.due_date < TODAY" class="chip late">已經晚了</span></p>
        </div>
        <table>
          <thead><tr><th>材料</th><th>還需要</th><th>庫存</th></tr></thead>
          <tbody>
            <tr v-for="m in o.materials" :key="m.ingredient_name">
              <th scope="row">{{ m.ingredient_name }}</th>
              <td>{{ qtyText(m.need_qty, m.unit) }}</td>
              <td>{{ qtyText(m.stock_qty, m.unit) }}</td>
            </tr>
          </tbody>
        </table>
        <div v-if="passed" class="row">
          <span v-if="o.wo_no === game.planning.shortage_wo" class="chip short">缺料，等補貨</span>
          <span v-if="o.wo_no === game.planning.first_wo" class="chip first">今天先做</span>
        </div>
        <div v-else class="row">
          <button class="btn small" :class="o.wo_no === game.planning.shortage_wo ? 'coral' : 'white'"
                  :aria-pressed="o.wo_no === game.planning.shortage_wo" @click="choose('shortage_wo', o.wo_no)">這張缺料</button>
          <button class="btn small" :class="o.wo_no === game.planning.first_wo ? 'mint' : 'white'"
                  :aria-pressed="o.wo_no === game.planning.first_wo" @click="choose('first_wo', o.wo_no)">先做這張</button>
        </div>
      </section>
      <AnswerPanel :level="3" :answer="game.planning" />
    </template>
  </main>
</template>
