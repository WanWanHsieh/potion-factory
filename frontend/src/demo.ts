// 瀏覽器展示版：不連後端，改從 demo-data.json 回答。只有 npm run build:demo 會用到。
// demo-data.json 由 backend/scripts/export_demo.py 從真正的 API 匯出，不要手動修改。
import data from './demo-data.json'
import type { CaseAnswer, CaseResult, MixupAnswer, PlanningAnswer, SpiritAnswer } from './types'

const lookup = (table: object, key: string) => (table as Record<string, unknown>)[key]

// 和 backend/app/routers/game.py 的 judge() 相同
function judgeRecall(answer: CaseAnswer): CaseResult {
  const items = (a: CaseAnswer) => new Set([a.quarantine_lot, ...a.potion_lots, ...a.stop_work_orders])
  const chosen = items(answer)
  const correct = items(data.recall.answer)
  const missed = [...correct].filter((x) => !chosen.has(x)).length // 該選但沒選
  const extra = [...chosen].filter((x) => !correct.has(x)).length // 不該選但選了
  const result = missed ? 'missed' : extra ? 'excess' : 'perfect'
  return { result, missed_count: missed, extra_count: extra, summary: result === 'perfect' ? data.recall.summary : null }
}

// 和 backend/app/routers/spirit.py 相同：由上往下比對關鍵字，先中先答
function askSpirit(question: string): SpiritAnswer {
  const page = data.spellbook.find((p) => p.keywords.some((word) => question.includes(word)))
  return page ? { answer: page.answer, source: page.source } : data.spiritUnknown
}

function answerOf(path: string, body: unknown): unknown {
  const [, root, id, action, step] = path.split('?')[0].split('/')
  if (root === 'work-orders') return id ? lookup(data.workOrders, id) : data.board
  if (root === 'lots') return lookup(data.traces, id)
  if (root === 'planning') return data.waitingOrders
  if (root === 'spirit') return askSpirit((body as { question: string }).question)
  if (action === 'hints') return data.hints[id as '1' | '2' | '3'][Number(step) - 1]
  if (id === '1') return judgeRecall(body as CaseAnswer)
  if (id === '2') {
    const { missing, wrong } = body as MixupAnswer
    return lookup(data.levels[2], `${missing}|${wrong}`)
  }
  const { shortage_wo, first_wo } = body as PlanningAnswer
  return lookup(data.levels[3], `${shortage_wo}|${first_wo}`)
}

// 參數和 api.ts 的 request() 一樣，畫面元件不必知道資料從哪裡來
export function demoRequest(path: string, options?: RequestInit): unknown {
  const found = answerOf(path, options?.body ? JSON.parse(String(options.body)) : null)
  if (!found) throw new Error('展示版沒有這筆資料')
  return structuredClone(found) // 給一份複本，畫面改了資料也不會影響下一次
}
