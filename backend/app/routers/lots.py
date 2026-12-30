"""材料批號追溯：這批材料用到哪些熬製單，做成了哪些藥水，賣給了誰。"""

from fastapi import APIRouter, HTTPException
from psycopg import Connection

from app.db import Conn
from app.schemas import LotTrace, TraceSummary, TraceWorkOrder

router = APIRouter(prefix="/lots")

LOT_SQL = """
SELECT l.id, l.lot_no, i.name AS ingredient_name, l.supplier, l.status
FROM ingredient_lots l
JOIN ingredients i ON i.id = l.ingredient_id
WHERE l.lot_no = %(lot_no)s
"""

# 用到這批材料的熬製單。
# 陷阱：同一批可以分次投料。WO-003 分兩次投 DRG-702，如果直接 JOIN 藥水批號，
# INVIS-001 會出現兩次，200 瓶就會算成 300 瓶。
# 所以 used 先把投料加總成「一張單一列」，再用子查詢取得藥水批號。
WORK_ORDERS_SQL = """
WITH used AS (
    SELECT work_order_id, sum(qty) AS used_qty
    FROM material_issues
    WHERE ingredient_lot_id = %(id)s
    GROUP BY work_order_id
)
SELECT w.wo_no, p.name AS potion_name, w.status, u.used_qty,
       coalesce(
           (SELECT jsonb_agg(jsonb_build_object(
                       'lot_no', pl.lot_no, 'qty', pl.qty, 'shipped_to', pl.shipped_to
                   ) ORDER BY pl.lot_no)
            FROM potion_lots pl
            WHERE pl.work_order_id = w.id),
           '[]'  -- 還在熬製、沒有成品時，回空陣列而不是 NULL
       ) AS potion_lots
FROM used u
JOIN work_orders w ON w.id = u.work_order_id
JOIN potions p ON p.id = w.potion_id
ORDER BY w.wo_no
"""


def find_trace(conn: Connection, lot_no: str) -> LotTrace | None:
    """查追溯結果，批號不存在時回傳 None。

    獨立成一個函式，是因為 game.py 判定結局時也要用同一套追溯。
    """
    lot = conn.execute(LOT_SQL, {"lot_no": lot_no}).fetchone()
    if lot is None:
        return None

    rows = conn.execute(WORK_ORDERS_SQL, {"id": lot["id"]}).fetchall()
    work_orders = [TraceWorkOrder(**row) for row in rows]

    # 每張單只出現一次，所以在 Python 裡直接加總就不會重複。
    # 沒有用過的批號，work_orders 是空的，下面每個 sum() 自然都是 0。
    potion_lots = [pl for wo in work_orders for pl in wo.potion_lots]
    total = sum(pl.qty for pl in potion_lots)
    shipped = sum(pl.qty for pl in potion_lots if pl.shipped_to is not None)

    return LotTrace(
        **lot,
        summary=TraceSummary(
            used_qty=sum(wo.used_qty for wo in work_orders),
            work_order_count=len(work_orders),
            bottles_total=total,
            bottles_shipped=shipped,
            bottles_in_stock=total - shipped,
        ),
        work_orders=work_orders,
    )


@router.get("/{lot_no}/trace", tags=["1. 查詢"], summary="材料批號追溯")
def trace_lot(lot_no: str, conn: Conn) -> LotTrace:
    trace = find_trace(conn, lot_no)
    if trace is None:
        raise HTTPException(404, f"找不到材料批號 {lot_no}")
    return trace
