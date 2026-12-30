"""第 2 關、第 3 關，以及每一關共用的提示。

和第 1 關一樣，程式裡不寫死答案，而是用資料算出來。
"""

from datetime import date

from fastapi import APIRouter, HTTPException
from psycopg import Connection

from app.db import Conn
from app.level_texts import HINTS, LESSONS
from app.routers.work_orders import get_work_order
from app.schemas import Hint, LevelResult, MixupAnswer, PlanningAnswer, WaitingOrder

router = APIRouter()

GAME_TODAY = date(2027, 1, 8)  # 故事中的今天
EXPLODED_WO = "WO-005"  # 第 2 關爆炸的那張單


# ---- 共用的提示 ----
@router.get("/cases/{case_id}/hints/{step}", tags=["2. 遊戲"], summary="看某一關的第幾段提示")
def get_hint(case_id: int, step: int) -> Hint:
    hints = HINTS.get(case_id, [])
    if not 1 <= step <= len(hints):
        raise HTTPException(404, "沒有這段提示")
    return Hint(step=step, total=len(hints), text=hints[step - 1])  # 清單從 0 開始數，所以減 1


def make_result(case_id: int, checks: dict[str, bool]) -> LevelResult:
    """把每個判斷的對錯整理成回饋。checks 的鍵是題目，值是有沒有答對。"""
    correct = all(checks.values())
    return LevelResult(
        correct=correct,
        feedback=[f"{name}：{'答對了' if ok else '再想想'}" for name, ok in checks.items()],
        lesson=LESSONS[case_id] if correct else None,
    )


# ---- 第 2 關：爆炸的大釜 ----
@router.post("/cases/2/answer", tags=["2. 遊戲"], summary="第 2 關：判定投料哪裡出錯")
def submit_mixup(answer: MixupAnswer, conn: Conn) -> LevelResult:
    # 材料比對已經在 work_orders.py 寫好了，直接拿來用：
    # short 是投得不夠，unplanned 是配方裡沒有卻投了。
    materials = get_work_order(EXPLODED_WO, conn).materials
    missing = {m.ingredient_code for m in materials if m.result == "short"}
    wrong = {m.ingredient_code for m in materials if m.result == "unplanned"}
    return make_result(2, {"忘了投的材料": answer.missing in missing, "投錯的材料": answer.wrong in wrong})


# ---- 第 3 關：今天先做哪一張 ----
# 一步一步算：
#   used    每個批號用掉多少
#   stock   每種材料還能用多少。封印和過期的批號不能用，所以不算
#   issued  每張單的每種材料已經投了多少
#   needs   每張單的每種材料還需要多少 = 應投量 - 已投量
WAITING_SQL = """
WITH used AS (
    SELECT ingredient_lot_id, sum(qty) AS qty
    FROM material_issues
    GROUP BY ingredient_lot_id
),
stock AS (
    SELECT l.ingredient_id, sum(l.qty_received - coalesce(u.qty, 0)) AS qty
    FROM ingredient_lots l
    LEFT JOIN used u ON u.ingredient_lot_id = l.id
    WHERE l.status = 'released' AND l.expires_on >= %(as_of)s
    GROUP BY l.ingredient_id
),
issued AS (
    SELECT m.work_order_id, l.ingredient_id, sum(m.qty) AS qty
    FROM material_issues m
    JOIN ingredient_lots l ON l.id = m.ingredient_lot_id
    GROUP BY m.work_order_id, l.ingredient_id
),
needs AS (
    SELECT w.id AS work_order_id, r.ingredient_id,
           r.qty_per_100 * w.planned_qty / 100 - coalesce(s.qty, 0) AS qty
    FROM work_orders w
    JOIN recipe_items r ON r.potion_id = w.potion_id
    LEFT JOIN issued s ON s.work_order_id = w.id AND s.ingredient_id = r.ingredient_id
    WHERE w.status IN ('planned', 'on_hold')
)
SELECT w.wo_no, p.name AS potion_name, w.planned_qty, w.due_date,
       jsonb_agg(jsonb_build_object(
           'ingredient_name', i.name, 'unit', i.unit,
           'need_qty', n.qty, 'stock_qty', coalesce(k.qty, 0)
       ) ORDER BY i.code) AS materials
FROM needs n
JOIN work_orders w ON w.id = n.work_order_id
JOIN potions p ON p.id = w.potion_id
JOIN ingredients i ON i.id = n.ingredient_id
LEFT JOIN stock k ON k.ingredient_id = n.ingredient_id
WHERE n.qty > 0  -- 已經投夠的材料不用再列。限制：材料全部投完的單會整張不見，目前的假資料沒有這種單
GROUP BY w.id, p.id
ORDER BY w.wo_no
"""


def find_waiting_orders(conn: Connection, as_of: date) -> list[WaitingOrder]:
    rows = conn.execute(WAITING_SQL, {"as_of": as_of}).fetchall()
    return [WaitingOrder(**row) for row in rows]


@router.get("/planning/waiting-orders", tags=["1. 查詢"], summary="還沒開始的熬製單和材料需求")
def list_waiting_orders(conn: Conn) -> list[WaitingOrder]:
    return find_waiting_orders(conn, GAME_TODAY)


@router.post("/cases/3/answer", tags=["2. 遊戲"], summary="第 3 關：判定先做哪一張")
def submit_planning(answer: PlanningAnswer, conn: Conn) -> LevelResult:
    orders = find_waiting_orders(conn, GAME_TODAY)
    # 只要有一種材料不夠，整張單就算缺料
    short = [o for o in orders if any(m.need_qty > m.stock_qty for m in o.materials)]
    ready = [o for o in orders if o not in short]
    if not ready:  # 例如自己把某個批號封印了，三張單就可能全部缺料
        raise HTTPException(409, "目前每張單都缺料，沒有可以先做的單。請檢查材料批號的狀態")
    first = min(ready, key=lambda o: o.due_date)  # 到期日最早的
    return make_result(
        3,
        {
            "缺料的熬製單": answer.shortage_wo in {o.wo_no for o in short},
            "要先做的熬製單": answer.first_wo == first.wo_no,
        },
    )
