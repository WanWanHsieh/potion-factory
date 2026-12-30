// 整個遊戲的狀態。每個畫面都 import 同一個 game，所以切換畫面時資料不會消失。
// reactive() 讓 Vue 知道資料變了，並自動更新畫面。
import { reactive } from 'vue'
import type { LevelId } from './levels'
import type {
  CaseAnswer, CaseResult, Hint, LevelResult, LotTrace, MixupAnswer, PlanningAnswer, SpiritAnswer, WorkOrderDetail,
} from './types'

// 第 1 關有四個畫面：office 廠長室、investigate 調查桌、recall 召回令、ending 結局
type Case1Screen = 'office' | 'investigate' | 'recall' | 'ending'
// 其他畫面：home 選關、mixup 第 2 關、planning 第 3 關
export type Screen = Case1Screen | 'home' | 'mixup' | 'planning'

// 第 1 關的進度
interface Case1State {
  case1Screen: Case1Screen
  workOrder: WorkOrderDetail | null
  trace: LotTrace | null
  traces: Record<string, LotTrace>
  cleared: string[]
  openedNotes: string[]
  chat: (SpiritAnswer & { question: string })[]
  answer: CaseAnswer
  result: CaseResult | null
}

interface GameState extends Case1State {
  screen: Screen
  guideOpen: boolean
  solved: LevelId[]
  hints: Record<LevelId, Hint[]>
  mixup: MixupAnswer
  planning: PlanningAnswer
  results: Record<2 | 3, LevelResult | null>
}

const SOLVED_KEY = 'potion-factory-solved' // 過關紀錄在瀏覽器裡的名稱

const newCase1 = (): Case1State => ({
  case1Screen: 'office', // 上次停在哪個畫面，從選關回來時會接著玩
  workOrder: null, // GET /work-orders/WO-002 的結果
  trace: null, // 目前正在看的追溯結果
  traces: {}, // 追溯過的所有結果，用材料批號查，線索筆記會用到
  cleared: [], // 標成排除的材料批號
  openedNotes: [], // 拆開過的紙條
  chat: [], // 和精靈的對話：{ question, answer, source }
  answer: { quarantine_lot: '', potion_lots: [], stop_work_orders: [] }, // 召回令，格式和 API 相同
  result: null, // 判定結果
})
const newMixup = (): MixupAnswer => ({ missing: '', wrong: '' })
const newPlanning = (): PlanningAnswer => ({ shortage_wo: '', first_wo: '' })

export const game = reactive<GameState>({
  screen: 'home',
  guideOpen: true, // 教學卡是否打開
  solved: loadSolved(), // 過關過的關卡
  hints: { 1: [], 2: [], 3: [] }, // 每一關看過的提示
  ...newCase1(),
  mixup: newMixup(), // 第 2 關選的答案
  planning: newPlanning(), // 第 3 關選的答案
  results: { 2: null, 3: null }, // 第 2、3 關的判定結果
})

export function goTo(screen: Screen) {
  game.screen = screen
  if (screen !== 'home' && screen !== 'mixup' && screen !== 'planning') game.case1Screen = screen
  window.scrollTo(0, 0)
}

// 這一輪玩到哪裡：還沒開始、玩到一半、已經過關
export function progressOf(level: LevelId): 'new' | 'playing' | 'done' {
  if (level === 1) {
    if (game.result?.result === 'perfect') return 'done'
    return game.case1Screen === 'office' ? 'new' : 'playing'
  }
  if (game.results[level]?.correct) return 'done'
  const answer = level === 2 ? game.mixup : game.planning
  return Object.values(answer).some(Boolean) ? 'playing' : 'new'
}

// 從選關畫面進入一關。玩到一半的會接著玩，過關的會重新開始。
export function enterLevel(level: LevelId) {
  if (progressOf(level) === 'done') return restart(level)
  goTo(firstScreen(level))
}

export function restart(level: LevelId) {
  game.hints[level] = []
  // 保留同一個 reactive 物件，只換掉內容
  if (level === 1) {
    Object.assign(game, newCase1())
  } else {
    if (level === 2) game.mixup = newMixup()
    else game.planning = newPlanning()
    game.results[level] = null
  }
  goTo(firstScreen(level))
}

function firstScreen(level: LevelId): Screen {
  if (level === 1) return game.case1Screen
  return level === 2 ? 'mixup' : 'planning'
}

// ---- 過關紀錄：存在瀏覽器裡，重新整理後還在 ----
export function markSolved(level: LevelId) {
  if (game.solved.includes(level)) return
  game.solved.push(level)
  try {
    localStorage.setItem(SOLVED_KEY, JSON.stringify(game.solved))
  } catch {
    // 瀏覽器不給存也沒關係，只是重新整理後要再過一次
  }
}

function loadSolved(): LevelId[] {
  try {
    const saved: unknown = JSON.parse(localStorage.getItem(SOLVED_KEY) ?? '[]')
    return ([1, 2, 3] as const).filter((id) => Array.isArray(saved) && saved.includes(id))
  } catch {
    return [] // 讀不到或內容壞掉，就當作還沒過關
  }
}
