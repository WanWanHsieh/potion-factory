<script setup lang="ts">
// 畫面 2：調查桌。左邊是嫌疑材料，中間是追溯結果，右邊是精靈。
import { computed, onMounted, ref } from 'vue'
import { getWorkOrder, traceLot } from '../api'
import letterwax from '../assets/letterwax.webp'
import logo from '../assets/logo.webp'
import { INGREDIENT_ICONS, NOTES, WO_NO } from '../case1'
import ClueBook from '../components/ClueBook.vue'
import GuideCard from '../components/GuideCard.vue'
import SpiritChat from '../components/SpiritChat.vue'
import StatusChip from '../components/StatusChip.vue'
import { game, goTo } from '../game'

const error = ref('')

onMounted(async () => {
  if (game.workOrder) return // 從召回令回來時不必再查一次
  try {
    game.workOrder = await getWorkOrder(WO_NO)
  } catch (e) {
    error.value = (e as Error).message
  }
})

// computed 會跟著 game 自動重算。材料裡的每個批號就是一個嫌疑。
const suspects = computed(() =>
  (game.workOrder?.materials ?? []).flatMap((m) =>
    m.lots.map((lot) => ({
      lotNo: lot.lot_no,
      name: `${m.ingredient_name} ${lot.qty} ${m.unit}`,
      icon: INGREDIENT_ICONS[m.ingredient_code],
      cleared: game.cleared.includes(lot.lot_no),
    })),
  ),
)
const remaining = computed(() => suspects.value.filter((s) => !s.cleared).length)

// 材料的單位（g 或 ml）在熬製單明細裡，追溯結果沒有
const unit = computed(
  () => game.workOrder?.materials.find((m) => m.ingredient_name === game.trace?.ingredient_name)?.unit ?? '',
)

// 追溯結果裡出現的藥水批號，有紙條的就列出來
const notes = computed(() =>
  (game.trace?.work_orders ?? [])
    .flatMap((w) => w.potion_lots)
    .filter((p) => NOTES[p.lot_no])
    .map((p) => ({ lotNo: p.lot_no, ...NOTES[p.lot_no], opened: game.openedNotes.includes(p.lot_no) })),
)

async function trace(lotNo: string) {
  error.value = ''
  try {
    game.trace = await traceLot(lotNo)
    game.traces[lotNo] = game.trace // 記進線索筆記
  } catch (e) {
    error.value = (e as Error).message
  }
}

function toggleCleared(lotNo: string) {
  game.cleared = game.cleared.includes(lotNo)
    ? game.cleared.filter((x) => x !== lotNo)
    : [...game.cleared, lotNo]
}
</script>

<template>
  <main class="layout">
    <GuideCard />
    <section class="panel suspects">
      <div v-if="game.workOrder">
        <h1>{{ game.workOrder.wo_no }}</h1>
        <p>{{ game.workOrder.potion_name }}，{{ game.workOrder.cauldron.slice(1) }} 號大釜，{{ game.workOrder.planned_qty }} 瓶</p>
      </div>
      <div class="between"><h2 class="small">可疑材料</h2><span class="muted">剩 {{ remaining }} 個</span></div>

      <div v-for="s in suspects" :key="s.lotNo" class="card suspect" :class="{ active: game.trace?.lot_no === s.lotNo }">
        <div class="suspect-head">
          <span class="icon-well"><img :src="s.icon" alt=""></span>
          <span><strong>{{ s.lotNo }}</strong>{{ s.name }}</span>
        </div>
        <div class="row">
          <button class="btn small" :class="game.trace?.lot_no === s.lotNo ? 'coral' : 'mint'" @click="trace(s.lotNo)">
            {{ game.trace?.lot_no === s.lotNo ? '追溯中' : '追溯' }}
          </button>
          <button class="btn small white" :class="{ pressed: s.cleared }" :aria-pressed="s.cleared" @click="toggleCleared(s.lotNo)">
            {{ s.cleared ? '已排除' : '標成排除' }}
          </button>
        </div>
      </div>
      <button class="btn coral push" @click="goTo('recall')">寫召回令</button>
    </section>

    <div class="desk">
      <section class="panel trace" aria-live="polite">
        <p v-if="error" class="error" role="alert">{{ error }}</p>
        <div v-if="!game.trace" class="empty">
          <img :src="logo" alt="" width="72">
          <h2>從哪一批查起？</h2>
          <p>按左邊的「追溯」，看看這批材料用在哪些藥水、賣給了誰。</p>
        </div>

        <template v-else>
          <div>
            <h2>{{ game.trace.lot_no }} 用到哪裡去了</h2>
            <p class="muted">{{ game.trace.ingredient_name }}，供應商：{{ game.trace.supplier }}</p>
          </div>
          <dl class="well stats">
            <div><dd>{{ game.trace.summary.used_qty }} {{ unit }}</dd><dt>總用量</dt></div>
            <div><dd>{{ game.trace.summary.work_order_count }} 張</dd><dt>熬製單</dt></div>
            <div><dd>{{ game.trace.summary.bottles_total }} 瓶</dd><dt>成品</dt></div>
            <div><dd>{{ game.trace.summary.bottles_shipped }} 瓶</dd><dt>已出貨</dt></div>
          </dl>

          <div class="flows">
            <div v-for="w in game.trace.work_orders" :key="w.wo_no" class="flow">
              <div class="flow-wo">
                <strong>{{ w.wo_no }}</strong><span>{{ w.potion_name }}</span>
                <StatusChip :status="w.status" /><small>投入 {{ w.used_qty }} {{ unit }}</small>
              </div>
              <div class="pipe" aria-hidden="true"></div>
              <div class="flow-lots">
                <div v-for="p in w.potion_lots" :key="p.lot_no" class="card flow-lot">
                  <img :src="logo" alt="" width="22"><strong>{{ p.lot_no }}</strong><span>{{ p.qty }} 瓶</span>
                  <span class="muted end">{{ p.shipped_to ?? '在倉庫' }}</span>
                </div>
                <div v-if="!w.potion_lots.length" class="well muted">還沒有成品</div>
              </div>
            </div>
          </div>

          <div v-if="notes.length" class="notes">
            <h2 class="small">收到的紙條</h2>
            <template v-for="n in notes" :key="n.lotNo">
              <button v-if="!n.opened" class="btn white note" @click="game.openedNotes.push(n.lotNo)">
                <img :src="letterwax" alt="" width="48">
                <span><strong>{{ n.from }}</strong><small>關於 {{ n.lotNo }}，還沒拆開</small></span>
              </button>
              <blockquote v-else class="card note-open"><strong>{{ n.from }}</strong>{{ n.text }}</blockquote>
            </template>
          </div>
        </template>
      </section>
      <ClueBook />
    </div>

    <SpiritChat />
  </main>
</template>
