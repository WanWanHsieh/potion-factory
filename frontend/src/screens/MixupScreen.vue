<script setup lang="ts">
// 第 2 關：爆炸的大釜。左邊是咒語書規定，右邊是實際投料，找出兩邊不一樣的地方。
import { computed, onMounted, ref } from 'vue'
import { getWorkOrder } from '../api'
import AnswerPanel from '../components/AnswerPanel.vue'
import CauldronArt from '../components/CauldronArt.vue'
import GuideCard from '../components/GuideCard.vue'
import { game } from '../game'
import { qtyText } from '../labels'
import type { WorkOrderDetail } from '../types'

const WO_NO = 'WO-005' // 爆炸的那張單
const order = ref<WorkOrderDetail | null>(null)
const error = ref('')

onMounted(async () => {
  try {
    order.value = await getWorkOrder(WO_NO)
  } catch (e) {
    error.value = (e as Error).message
  }
})

const passed = computed(() => game.results[2]?.correct ?? false)
// API 把兩邊的材料放在同一份清單。應投量大於 0 的是咒語書規定，已投量大於 0 的是實際投料。
const required = computed(() => (order.value?.materials ?? []).filter((m) => m.required_qty > 0))
const issued = computed(() => (order.value?.materials ?? []).filter((m) => m.issued_qty > 0))
</script>

<template>
  <main class="layout">
    <GuideCard />
    <section class="panel scene">
      <CauldronArt class="scene-art" :exploded="!passed" />
      <div class="scene-text">
        <h1>{{ passed ? '大釜修好了' : '2 號大釜爆炸了' }}</h1>
        <p v-if="passed">原因找到了，大釜又可以開工了。</p>
        <p v-else>熬治療藥水（{{ WO_NO }}）時，大釜突然爆炸。維修員說大釜沒有壞，是材料投錯了。</p>
      </div>
    </section>
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <template v-if="order">
      <section class="panel side">
        <!-- 過關後 disabled，答案就不能再改 -->
        <fieldset :disabled="passed">
          <legend>咒語書規定<small class="muted legend-note">點出忘了投的</small></legend>
          <label v-for="m in required" :key="m.ingredient_code" class="card option">
            <input v-model="game.mixup.missing" type="radio" name="missing" :value="m.ingredient_code">
            <span><strong>{{ m.ingredient_name }}</strong></span>{{ qtyText(m.required_qty, m.unit) }}
          </label>
        </fieldset>
      </section>
      <section class="panel side">
        <fieldset :disabled="passed">
          <legend>大釜裡實際投的<small class="muted legend-note">點出投錯的</small></legend>
          <label v-for="m in issued" :key="m.ingredient_code" class="card option">
            <input v-model="game.mixup.wrong" type="radio" name="wrong" :value="m.ingredient_code">
            <span><strong>{{ m.ingredient_name }}</strong></span>{{ qtyText(m.issued_qty, m.unit) }}
          </label>
        </fieldset>
      </section>
      <AnswerPanel :level="2" :answer="game.mixup" />
    </template>
  </main>
</template>
