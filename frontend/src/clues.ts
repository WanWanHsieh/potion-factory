// 線索：把追溯過的結果整理成筆記，教學卡和線索筆記共用。
// 這裡只整理玩家自己查到的事，不判斷誰是元凶。
import { computed } from 'vue'
import { COMPLAINT_LOT, NOTES } from './case1'
import { game } from './game'

interface Finding {
  text: string
  kind: 'good' | 'bad' | ''
  sealed?: boolean // 紙條還沒拆才有
}

// 客訴那張熬製單用到的所有材料批號，也就是全部的嫌疑
export const suspectLots = computed(() =>
  (game.workOrder?.materials ?? []).flatMap((m) => m.lots.map((lot) => lot.lot_no)),
)

// 每批追溯過的材料：用在哪些藥水、哪些熬製單還在熬
export const clues = computed(() =>
  suspectLots.value
    .filter((lotNo) => game.traces[lotNo])
    .map((lotNo) => {
      const { ingredient_name, work_orders } = game.traces[lotNo]
      return {
        lotNo,
        name: ingredient_name,
        potions: work_orders.flatMap((w) => w.potion_lots).map((p) => ({ lotNo: p.lot_no, ...finding(p.lot_no) })),
        brewing: work_orders.filter((w) => w.status === 'brewing').map((w) => w.wo_no),
      }
    }),
)

// 還有紙條沒拆的材料批號
export const lotsWithSealedNotes = computed(() =>
  clues.value.filter((c) => c.potions.some((p) => p.sealed)).map((c) => c.lotNo),
)

// 目前對一瓶藥水知道多少：客訴、紙條沒拆、紙條說沒事，或什麼都不知道
function finding(potionLot: string): Finding {
  if (potionLot === COMPLAINT_LOT) return { text: '喝了長出尾巴', kind: 'bad' }
  if (!NOTES[potionLot]) return { text: '', kind: '' }
  if (!game.openedNotes.includes(potionLot)) return { text: '紙條還沒拆', kind: '', sealed: true }
  return { text: '喝了沒事', kind: 'good' }
}
