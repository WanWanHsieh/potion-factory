<script setup lang="ts">
// 新手教學卡。看玩家做到哪裡，就顯示那一步的說明。教學只教方法，不公布答案；想看答案要按下面的提示。
import { computed } from 'vue'
import { clues, lotsWithSealedNotes, suspectLots } from '../clues'
import { COMPLAINT_LOT } from '../case1'
import { DEMO } from '../labels'
import { game } from '../game'
import { levelOf } from '../levels'
import HintBox from './HintBox.vue'

// 每一步的內容。問號代表可有可無。
interface Guide {
  step?: number // 第幾步
  title: string
  lines: string[]
  example?: string
}

const level = computed(() => levelOf(game.screen))
const totalSteps = computed(() => (level.value === 1 ? 4 : 2)) // 第 1 關四步，其他兩步

const guide = computed<Guide>(() => {
  if (game.screen === 'office') return officeGuide
  if (game.screen === 'mixup') return mixupGuide()
  if (game.screen === 'planning') return planningGuide()
  return game.screen === 'recall' ? recallGuide() : investigateGuide()
})

const officeGuide: Guide = {
  title: '你的任務',
  lines: [
    `飛行員喝了 ${COMPLAINT_LOT} 後長出尾巴。這瓶藥水用了好幾批材料，其中一批有問題。`,
    '找出是哪一批，再收回所有用過它的藥水。先按「打開 WO-002 開始調查」。',
  ],
}

function investigateGuide(): Guide {
  const total = suspectLots.value.length
  const traced = clues.value.length
  if (!total || traced < total) {
    return {
      step: 1,
      title: '追溯每一批材料',
      lines: [
        '可疑材料每批都按一次「追溯」，看它還用在哪些藥水。',
        `結果會自動記在下面的線索筆記。目前查了 ${traced}／${total || '…'} 批。`,
      ],
    }
  }
  if (lotsWithSealedNotes.value.length) {
    return {
      step: 2,
      title: '拆開紙條',
      lines: [
        '有人喝過其他藥水，寫了紙條給你。紙條在追溯結果的最下面，按一下就會拆開。',
        `再按一次這些材料的「追溯」，就看得到還沒拆的紙條：${lotsWithSealedNotes.value.join('、')}`,
      ],
    }
  }
  const remaining = total - game.cleared.length
  if (remaining > 1) {
    return {
      step: 3,
      title: '用紙條排除材料',
      lines: [
        '記住一條規則：材料有問題的話，用它做的藥水喝了一定會出事。',
        '看線索筆記：如果有一瓶用了這批材料，喝了卻沒事，代表什麼？想通了，就把沒問題的材料「標成排除」。',
      ],
      example: '例子：蛋糕和餅乾用了同一包麵粉。蛋糕吃了肚子痛，餅乾吃了沒事，所以問題不在麵粉，要查蛋糕的其他材料。',
    }
  }
  if (remaining === 0) {
    return {
      step: 3,
      title: '全部都排除了',
      lines: ['可是飛行員真的長出尾巴了，一定有一批有問題。看看哪一批沒有「喝了沒事」的藥水支持，再按一次「已排除」取消。'],
    }
  }
  return {
    step: 4,
    title: '只剩一批了',
    lines: [
      '先檢查：你排除的每一批，在線索筆記裡都有「喝了沒事」的藥水嗎？沒有的話，不能算排除。',
      '確定後按「寫召回令」。線索筆記會跟著你過去，不用抄。',
    ],
  }
}

function recallGuide(): Guide {
  const lot = game.answer.quarantine_lot
  // 還沒查完就先來寫召回令：提醒回去查，但不擋玩家
  const unfinished =
    clues.value.length < suspectLots.value.length ||
    lotsWithSealedNotes.value.length > 0 ||
    suspectLots.value.length - game.cleared.length !== 1
  if (!lot && unfinished) {
    return {
      step: 4,
      title: '還沒查完',
      lines: ['嫌疑還沒縮小到一批，或還有線索沒看。建議先按「回調查桌」，照教學查完再回來。'],
    }
  }
  if (!lot) {
    return {
      step: 4,
      title: '選出要封印的材料',
      lines: ['選你在調查桌推理後剩下的那一批。還不確定的話，可以按「回調查桌」。'],
    }
  }
  if (!game.traces[lot]) {
    return { step: 4, title: '這批還沒追溯', lines: [`你還不知道 ${lot} 用在哪裡。先按「回調查桌」追溯它。`] }
  }
  return {
    step: 4,
    title: '決定召回範圍',
    lines: [
      `你選了 ${lot}。如果它真的有問題，用過它的藥水喝了都會出事，還沒出貨的也一樣。`,
      `在線索筆記找到 ${lot}，把那一格的藥水批號都勾起來，熬製中的單也要停。其他的不要勾。`,
      '勾之前再看一眼：這一格裡有沒有「喝了沒事」的藥水？有的話，想想這批材料真的有問題嗎。',
    ],
  }
}

// ---- 第 2 關 ----
function mixupGuide(): Guide {
  if (game.results[2]?.correct) return passedGuide
  if (!game.mixup.missing) {
    return {
      step: 1,
      title: '找出忘了投的材料',
      lines: ['先看「咒語書規定」的第一項，再到「大釜裡實際投的」找有沒有同樣的材料。', '一項一項找，找不到的那一項就是忘了投，在「咒語書規定」點它。'],
      example: '例子：食譜寫了糖，廚房紀錄裡卻沒有糖，就是忘了放。',
    }
  }
  if (!game.mixup.wrong) {
    return {
      step: 2,
      title: '找出投錯的材料',
      lines: ['這次反過來，從「大釜裡實際投的」一項一項到「咒語書規定」找。', '咒語書沒有寫、大釜裡卻有的那一項就是投錯，在「大釜裡實際投的」點它。'],
      example: '例子：食譜沒有鹽，廚房紀錄裡卻有鹽，就是放錯了。',
    }
  }
  return submitGuide
}

// ---- 第 3 關 ----
function planningGuide(): Guide {
  if (game.results[3]?.correct) return passedGuide
  if (!game.planning.shortage_wo) {
    return {
      step: 1,
      title: '找出缺料的單',
      lines: ['每張單的每種材料，都比一比「還需要」和「庫存」。', '只要有一種材料的庫存比較少，這張單就做不完。在那張單按「這張缺料」。'],
      example: '例子：做蛋糕要 4 顆蛋，冰箱只有 3 顆。麵粉再多也做不成。',
    }
  }
  if (!game.planning.first_wo) {
    return {
      step: 2,
      title: '選出要先做的單',
      lines: ['缺料的單先不看，剩下的單材料都夠。', '比一比到期日，最早到期的先做。在那張單按「先做這張」。'],
      example: '例子：兩份作業都能寫，先寫比較早要交的那一份。',
    }
  }
  return submitGuide
}

const submitGuide: Guide = {
  step: 2,
  title: '兩個都選好了',
  lines: ['再檢查一次，確定後按最下面的「送出答案」。答錯沒有關係，可以改了再送。'],
}
const passedGuide: Guide = {
  title: '過關了',
  lines: [`最下面有這一關的說明，還有${DEMO ? '技術重點' : '面試時可以怎麼講'}。`],
}
</script>

<template>
  <section class="panel guide" aria-label="新手教學" aria-live="polite">
    <div class="between">
      <h2 class="small"><span v-if="guide.step" class="chip guide-step">教學 {{ guide.step }}／{{ totalSteps }}</span>{{ guide.title }}</h2>
      <button class="btn white small" :aria-expanded="game.guideOpen" @click="game.guideOpen = !game.guideOpen">
        {{ game.guideOpen ? '收起教學' : '打開教學' }}
      </button>
    </div>
    <div v-if="game.guideOpen" class="guide-body">
      <p v-for="line in guide.lines" :key="line">{{ line }}</p>
      <p v-if="guide.example" class="well">{{ guide.example }}</p>
    </div>
    <!-- 廠長室只是讀信，還不需要提示。key 讓每一關都有自己的提示框 -->
    <HintBox v-if="game.screen !== 'office' && guide !== passedGuide" :key="level" :level="level" />
  </section>
</template>
