<script setup lang="ts">
// 畫面 1：廠長室。讀客訴信，看今天的工單看板。
import { onMounted, ref } from 'vue'
import { getWorkOrders } from '../api'
import factory from '../assets/factory.webp'
import flyer from '../assets/flyer.webp'
import letterwax from '../assets/letterwax.webp'
import { COMPLAINT_LOT, TODAY, WO_NO } from '../case1'
import GuideCard from '../components/GuideCard.vue'
import StatusChip from '../components/StatusChip.vue'
import { goTo } from '../game'
import type { WorkOrderItem } from '../types'

const orders = ref<WorkOrderItem[]>([])
const error = ref('')

// 畫面出現後才呼叫 API
onMounted(async () => {
  try {
    const data = await getWorkOrders({ as_of: TODAY, due_to: TODAY, limit: 100 })
    // 看板只顯示還沒結束的單
    orders.value = data.items.filter((o) => ['planned', 'brewing', 'on_hold'].includes(o.status))
  } catch (e) {
    // catch 拿到的 e 型別不明。request() 只會丟 Error，所以用 as Error 告訴 TypeScript
    error.value = (e as Error).message
  }
})
</script>

<template>
  <main class="layout wide-gap">
    <GuideCard />
    <article class="paper letter">
      <div class="paper-front">
        <div class="letter-head">
          <div>
            <p class="muted">寄件人：掃帚快遞</p>
            <h1>我們的飛行員<br>長出尾巴了</h1>
          </div>
          <img :src="letterwax" alt="" width="104">
        </div>
        <img class="photo" :src="flyer" alt="戴護目鏡的飛行員騎著掃帚，身後長出一條橘色長尾巴">
        <p class="letter-text">
          廠長您好：本公司的飛行員今早喝了貴廠的飛行藥水，飛得很順利，但落地後長出了一條尾巴。請盡快處理，他已經不小心掃倒三個花瓶了。
        </p>
        <p class="letter-lots">
          <span>瓶身批號 <strong>{{ COMPLAINT_LOT }}</strong></span>
          <span>熬製單 <strong>{{ WO_NO }}</strong></span>
        </p>
        <button class="btn coral" @click="goTo('investigate')">打開 {{ WO_NO }} 開始調查</button>
      </div>
    </article>

    <div class="office-right">
      <section class="panel lilac">
        <img class="factory" :src="factory" alt="工廠裡的三座大釜，廠長和維修員站在前面">
        <div class="captions"><span>隱形藥水 熬製中</span><span>等待維修</span><span>飛行藥水 熬製中</span></div>
      </section>

      <section class="panel">
        <h2>今天的工單看板</h2>
        <p v-if="error" class="error" role="alert">{{ error }}</p>
        <div v-else class="table-scroll">
          <table>
            <thead><tr><th>熬製單</th><th>藥水</th><th>大釜</th><th>狀態</th><th>到期</th></tr></thead>
            <tbody>
              <tr v-for="o in orders" :key="o.wo_no">
                <th scope="row">{{ o.wo_no }}</th>
                <td>{{ o.potion_name }}</td>
                <td>{{ o.cauldron }}</td>
                <td><StatusChip :status="o.status" /></td>
                <td :class="{ late: o.days_overdue }">{{ o.days_overdue ? `延誤 ${o.days_overdue} 天` : '今天' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </main>
</template>
