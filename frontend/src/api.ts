// 所有呼叫後端的地方都集中在這裡，畫面元件不直接用 fetch。
import type {
  CaseAnswer, CaseResult, Hint, LevelResult, LotTrace, MixupAnswer, PlanningAnswer, SpiritAnswer, WaitingOrder,
  WorkOrderDetail, WorkOrderFilter, WorkOrderList,
} from './types'

// <T> 是泛型：呼叫時才決定回傳哪一種資料，例如 request<LotTrace>(...) 會得到 LotTrace。
// 這只是告訴 TypeScript 資料長什麼樣子，執行時不會真的檢查。
async function request<T>(path: string, options?: RequestInit): Promise<T> {
  // 展示版沒有後端。一般版打包時，這一行和展示資料都會被拿掉
  if (import.meta.env.MODE === 'demo') return (await import('./demo')).demoRequest(path, options) as T
  let res: Response
  try {
    res = await fetch(path, options)
  } catch {
    throw new Error('連不到後端，請確認 uvicorn 正在執行')
  }
  const body = await res.json().catch(() => null)
  // FastAPI 的錯誤訊息放在 detail。422 的 detail 是陣列，所以只取文字型的。
  if (!res.ok) throw new Error(typeof body?.detail === 'string' ? body.detail : `發生錯誤（${res.status}）`)
  return body
}

const post = <T>(path: string, data: unknown) =>
  request<T>(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

export function getWorkOrders(filter: WorkOrderFilter) {
  // 網址參數只能是文字，所以數字和布林值要先轉成字串
  const params = Object.entries(filter).map(([key, value]) => [key, String(value)])
  return request<WorkOrderList>(`/work-orders?${new URLSearchParams(params)}`)
}
export const getWorkOrder = (woNo: string) => request<WorkOrderDetail>(`/work-orders/${woNo}`)
export const traceLot = (lotNo: string) => request<LotTrace>(`/lots/${lotNo}/trace`)
export const askSpirit = (question: string) => post<SpiritAnswer>('/spirit/ask', { question })
export const submitAnswer = (caseId: number, answer: CaseAnswer) => post<CaseResult>(`/cases/${caseId}/answer`, answer)
// 第 2、3 關共用。兩關的答案欄位不同，但回傳的格式一樣。
export const submitLevel = (level: 2 | 3, answer: MixupAnswer | PlanningAnswer) =>
  post<LevelResult>(`/cases/${level}/answer`, answer)
export const getHint = (level: number, step: number) => request<Hint>(`/cases/${level}/hints/${step}`)
export const getWaitingOrders = () => request<WaitingOrder[]>('/planning/waiting-orders')
