"""熬製單（工單）的兩支 API：清單，以及單一熬製單的明細。"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.db import Conn
from app.schemas import WorkOrderDetail, WorkOrderFilter, WorkOrderList

router = APIRouter(prefix="/work-orders")

# 篩選條件。沒傳的參數是 NULL，那一行就等於沒有條件。
# %(status)s 這種寫法由 psycopg 帶入值，可以避免 SQL injection。
# 延誤：到期日早於 as_of，而且單子還沒結束。到期當天不算。
FROM_WHERE = """
FROM work_orders w
JOIN potions p ON p.id = w.potion_id
WHERE (%(status)s::text IS NULL OR w.status = %(status)s)
  AND (%(cauldron)s::text IS NULL OR w.cauldron = %(cauldron)s)
  AND (%(due_from)s::date IS NULL OR w.due_date >= %(due_from)s)
  AND (%(due_to)s::date IS NULL OR w.due_date <= %(due_to)s)
  AND (NOT %(overdue)s
       OR (w.due_date < %(as_of)s AND w.status IN ('planned', 'brewing', 'on_hold')))
"""

COUNT_SQL = "SELECT count(*) AS total" + FROM_WHERE

LIST_SQL = (
    """
SELECT w.wo_no, p.name AS potion_name, w.cauldron, w.status, w.planned_qty, w.due_date,
       CASE WHEN w.status IN ('planned', 'brewing', 'on_hold')
            THEN greatest(%(as_of)s::date - w.due_date, 0)
            ELSE 0
       END AS days_overdue
"""
    + FROM_WHERE
    + """
ORDER BY w.due_date, w.wo_no
LIMIT %(limit)s OFFSET %(offset)s
"""
)


@router.get("", tags=["1. 查詢"], summary="熬製單清單")
def list_work_orders(filters: Annotated[WorkOrderFilter, Query()], conn: Conn) -> WorkOrderList:
    # FastAPI 看到 Query()，就把網址 ? 後面的參數全部收進 WorkOrderFilter 並檢查格式，
    # 格式不對會自動回 422，根本不會執行到這裡。
    params = filters.model_dump()  # 模型轉成 dict，名稱對應 SQL 裡的 %(名稱)s

    # 總筆數要在分頁之前算，所以另外查一次。
    total = conn.execute(COUNT_SQL, params).fetchone()["total"]
    items = conn.execute(LIST_SQL, params).fetchall()

    # items 是 list[dict]，Pydantic 會把每個 dict 檢查並轉成 WorkOrderItem。
    return WorkOrderList(total=total, items=items)


# 單頭：這張單本身的資料
HEADER_SQL = """
SELECT w.id, w.wo_no, p.name AS potion_name, w.cauldron, w.status, w.planned_qty, w.due_date, w.note
FROM work_orders w
JOIN potions p ON p.id = w.potion_id
WHERE w.wo_no = %(wo_no)s
"""

# 材料比對：「該投多少」和「實際投了多少」放在一起看。
# WITH 先把問題拆成三張暫時的表，最後再合併：
#   required    咒語書規定的應投量
#   per_lot     每個批號投了多少（同一批號可能分次投料，所以要 sum）
#   issued      每種材料投了多少，順便把批號收成一個 JSON 陣列
# 最後用 FULL JOIN，因為兩邊都可能有對方沒有的材料：
#   咒語書有、實際沒投 → 缺料；實際有投、咒語書沒有 → 投錯料。
MATERIALS_SQL = """
WITH required AS (
    SELECT r.ingredient_id, r.qty_per_100 * w.planned_qty / 100 AS qty
    FROM work_orders w
    JOIN recipe_items r ON r.potion_id = w.potion_id
    WHERE w.id = %(id)s
),
per_lot AS (
    SELECT l.ingredient_id, l.lot_no, sum(m.qty) AS qty
    FROM material_issues m
    JOIN ingredient_lots l ON l.id = m.ingredient_lot_id
    WHERE m.work_order_id = %(id)s
    GROUP BY l.ingredient_id, l.lot_no
),
issued AS (
    SELECT ingredient_id, sum(qty) AS qty,
           jsonb_agg(jsonb_build_object('lot_no', lot_no, 'qty', qty) ORDER BY lot_no) AS lots
    FROM per_lot
    GROUP BY ingredient_id
)
SELECT i.code AS ingredient_code, i.name AS ingredient_name, i.unit,
       coalesce(r.qty, 0) AS required_qty,
       coalesce(s.qty, 0) AS issued_qty,
       CASE WHEN r.qty IS NULL THEN 'unplanned'
            WHEN coalesce(s.qty, 0) < r.qty THEN 'short'
            WHEN s.qty > r.qty THEN 'over'
            ELSE 'ok'
       END AS result,
       coalesce(s.lots, '[]') AS lots
FROM required r
FULL JOIN issued s ON s.ingredient_id = r.ingredient_id
JOIN ingredients i ON i.id = coalesce(r.ingredient_id, s.ingredient_id)
ORDER BY i.code
"""

POTION_LOTS_SQL = """
SELECT lot_no, qty, shipped_to
FROM potion_lots
WHERE work_order_id = %(id)s
ORDER BY lot_no
"""


@router.get("/{wo_no}", tags=["1. 查詢"], summary="單一熬製單")
def get_work_order(wo_no: str, conn: Conn) -> WorkOrderDetail:
    header = conn.execute(HEADER_SQL, {"wo_no": wo_no}).fetchone()
    if header is None:  # fetchone() 查不到資料時回傳 None
        raise HTTPException(404, f"找不到熬製單 {wo_no}")

    materials = conn.execute(MATERIALS_SQL, {"id": header["id"]}).fetchall()
    potion_lots = conn.execute(POTION_LOTS_SQL, {"id": header["id"]}).fetchall()

    # **header 會把單頭的每個欄位展開成參數。多出來的 id 不在 WorkOrderDetail 裡，會被忽略。
    return WorkOrderDetail(**header, materials=materials, potion_lots=potion_lots)
