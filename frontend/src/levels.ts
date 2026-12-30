// 選關畫面的關卡清單。這裡沒有答案，答案在後端（線上展示版則在 demo-data.json）。
import type { Screen } from './game'

export type LevelId = 1 | 2 | 3

interface Level {
  id: LevelId
  title: string
  story: string
  concept: string // 對應的 MES 觀念
}

export const LEVELS: Level[] = [
  {
    id: 1,
    title: '長尾巴的飛行員',
    story: '有人喝了飛行藥水長出尾巴。找出有問題的材料，把藥水收回來。',
    concept: '批號追溯與召回',
  },
  {
    id: 2,
    title: '爆炸的大釜',
    story: '治療藥水熬到一半，大釜爆炸了。比對咒語書，找出投料哪裡出錯。',
    concept: '投料防錯',
  },
  {
    id: 3,
    title: '今天先做哪一張',
    story: '大釜修好了，三張熬製單在排隊。看材料夠不夠，決定先做哪一張。',
    concept: '缺料檢查與排程',
  },
]

// 這個畫面屬於哪一關。第 1 關有好幾個畫面，所以其他的都算第 1 關。
export function levelOf(screen: Screen): LevelId {
  if (screen === 'mixup') return 2
  return screen === 'planning' ? 3 : 1
}
