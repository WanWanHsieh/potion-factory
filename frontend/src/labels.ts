// 把 API 的英文代碼換成畫面上的中文
import type { WorkOrderStatus } from './types'

// 用 WorkOrderStatus 當鍵，少寫一種狀態就會被 TypeScript 指出來
export const STATUS: Record<WorkOrderStatus, { text: string; color: string }> = {
  planned: { text: '未開始', color: '#e6e3ee' },
  brewing: { text: '熬製中', color: '#d9c8ff' },
  on_hold: { text: '暫停', color: '#ffc4b5' },
  completed: { text: '已完成', color: '#ffffff' },
  exploded: { text: '爆炸', color: '#ffb0a0' },
}

// 數量加單位。資料庫的 piece 顯示成「個」，g 和 ml 照原樣。
export const qtyText = (qty: number, unit: string) => `${qty} ${unit === 'piece' ? '個' : unit}`

// 本機練習版保留面試說法，線上展示版改寫成「技術重點」
export const DEMO = import.meta.env.MODE === 'demo'
export const INTERVIEW_TITLE = DEMO ? '技術重點' : '面試可以這樣講'
