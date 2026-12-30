// API 的資料型別。內容要和後端 backend/app/schemas.py 一致，那邊改了這裡也要跟著改。
// 後端的 str | None 在這裡寫成 string | null；date 經過 JSON 之後會變成字串。

export type WorkOrderStatus = 'planned' | 'brewing' | 'on_hold' | 'completed' | 'exploded'
export type Cauldron = 'C1' | 'C2' | 'C3'

// ---- 1. 熬製單清單 ----
export interface WorkOrderItem {
  wo_no: string
  potion_name: string
  cauldron: Cauldron
  status: WorkOrderStatus
  planned_qty: number
  due_date: string
  days_overdue: number
}

export interface WorkOrderList {
  total: number
  items: WorkOrderItem[]
}

// 查詢條件。問號代表可以不給。
export interface WorkOrderFilter {
  status?: WorkOrderStatus
  cauldron?: Cauldron
  due_from?: string
  due_to?: string
  overdue?: boolean
  as_of?: string
  limit?: number
  offset?: number
}

// ---- 2. 單一熬製單 ----
export interface LotUsage {
  lot_no: string
  qty: number
}

export interface MaterialCheck {
  ingredient_code: string
  ingredient_name: string
  unit: string
  required_qty: number
  issued_qty: number
  result: 'ok' | 'short' | 'over' | 'unplanned'
  lots: LotUsage[]
}

export interface PotionLot {
  lot_no: string
  qty: number
  shipped_to: string | null // null 代表還在倉庫
}

export interface WorkOrderDetail {
  wo_no: string
  potion_name: string
  cauldron: Cauldron
  status: WorkOrderStatus
  planned_qty: number
  due_date: string
  note: string | null
  materials: MaterialCheck[]
  potion_lots: PotionLot[]
}

// ---- 3. 材料批號追溯 ----
export interface TraceSummary {
  used_qty: number
  work_order_count: number
  bottles_total: number
  bottles_shipped: number
  bottles_in_stock: number
}

export interface TraceWorkOrder {
  wo_no: string
  potion_name: string
  status: WorkOrderStatus
  used_qty: number
  potion_lots: PotionLot[]
}

export interface LotTrace {
  lot_no: string
  ingredient_name: string
  supplier: string
  status: 'released' | 'quarantined'
  summary: TraceSummary
  work_orders: TraceWorkOrder[]
}

// ---- 4. 關卡判定 ----
export interface CaseAnswer {
  quarantine_lot: string
  potion_lots: string[]
  stop_work_orders: string[]
}

export interface RecallSummary {
  bottles_total: number
  bottles_shipped: number
  bottles_in_stock: number
}

export interface CaseResult {
  result: 'perfect' | 'missed' | 'excess'
  missed_count: number
  extra_count: number
  summary: RecallSummary | null // 只有 perfect 才有
}

// ---- 5. 咒語書精靈 ----
export interface SpiritAnswer {
  answer: string
  source: string | null // null 代表咒語書查不到
}

// ---- 6. 第 2、3 關 ----
export interface PlanMaterial {
  ingredient_name: string
  unit: string
  need_qty: number // 還需要投多少
  stock_qty: number // 倉庫裡還能用多少
}

export interface WaitingOrder {
  wo_no: string
  potion_name: string
  planned_qty: number
  due_date: string
  materials: PlanMaterial[]
}

// 第 2 關的答案，填材料代碼
export interface MixupAnswer {
  missing: string // 忘了投的
  wrong: string // 投錯的
}

// 第 3 關的答案，填熬製單號
export interface PlanningAnswer {
  shortage_wo: string // 缺料的
  first_wo: string // 要先做的
}

export interface Lesson {
  reason: string
  mes: string
  interview: string
}

export interface LevelResult {
  correct: boolean
  feedback: string[]
  lesson: Lesson | null // 全對才有
}

export interface Hint {
  step: number
  total: number
  text: string
}
