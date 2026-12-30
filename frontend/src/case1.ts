// 第一關固定不變的內容。這裡沒有答案，答案在後端（線上展示版則在 demo-data.json）。
import cloud from './assets/cloud.webp'
import dew from './assets/dew.webp'
import dragon from './assets/dragon.webp'

export const CASE_ID = 1
export const TODAY = '2027-01-08' // 故事中的今天
export const WO_NO = 'WO-002' // 客訴信上的熬製單
export const COMPLAINT_LOT = 'FLY-001' // 飛行員喝的那一批
export const MAX_QUESTIONS = 3

// Record<string, string> 代表「用文字查文字」的對照表
export const INGREDIENT_ICONS: Record<string, string> = { CLOUD: cloud, DEW: dew, DRAGON: dragon }

// 追溯結果出現對應的藥水批號時，玩家才會收到紙條。
export const NOTES: Record<string, { from: string; text: string }> = {
  'FLY-003': { from: '品管便條', text: '今早試喝 FLY-003。飛得很穩，落地後也沒有任何異狀。' },
  'HEAL-001': { from: '王城醫院', text: 'HEAL-001 用了一個多星期，病人都恢復得很好，沒有異狀。' },
  'LUCK-001': { from: '占卜街商會', text: 'LUCK-001 賣得很好！客人都說運氣變好了，沒有人不舒服。' },
}

// 召回令上可以勾選的項目
export const RECALL_POTIONS = [
  { id: 'HEAL-001', info: '100 瓶', where: '已出貨：王城醫院' },
  { id: 'HEAL-002', info: '100 瓶', where: '在倉庫，等待品管' },
  { id: 'FLY-001', info: '60 瓶', where: '已出貨：掃帚快遞' },
  { id: 'FLY-002', info: '40 瓶', where: '已出貨：天空郵局' },
  { id: 'FLY-003', info: '200 瓶', where: '在倉庫' },
  { id: 'INVIS-001', info: '100 瓶', where: '在倉庫' },
  { id: 'LUCK-001', info: '100 瓶', where: '已出貨：占卜街商會' },
]
export const RECALL_WORK_ORDERS = [
  { id: 'WO-007', info: '隱形藥水', where: '1 號大釜熬製中' },
  { id: 'WO-010', info: '飛行藥水', where: '3 號大釜熬製中' },
]
