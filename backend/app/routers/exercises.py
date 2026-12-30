"""練習題：把每個 raise HTTPException(501, ...) 換成你自己的程式。

題目說明在「程式碼導覽與練習題」文件，驗收測試在 backend/exercises/。
需要的 Pydantic 模型請自己加到 schemas.py，再 import 進來。
"""

from fastapi import APIRouter, HTTPException
from app.db import Conn
from fastapi import APIRouter, HTTPException, Query
from app.schemas import LotStatusUpdate, StockItem

router = APIRouter(tags=["3. 練習題"])


# 第 1 題：列出所有藥水
@router.get("/potions", summary="第 1 題：藥水清單")
def list_potions(conn: Conn) -> list[dict]:
    sql = "SELECT code, name FROM potions ORDER BY code"
    return conn.execute(sql).fetchall()


# 第 2 題：照咒語書算出要準備多少材料
@router.get("/potions/{code}/recipe", summary="第 2 題：備料計算")
def get_recipe(code: str, conn: Conn, bottles: int = Query(100, ge=1)):
    sql = "SELECT id, code, name FROM potions WHERE code = %(code)s"
    potion = conn.execute(sql, {"code": code}).fetchone()
    if potion is None:
        raise HTTPException(404, f"找不到藥水 {code}")
    items_sql = """
        SELECT i.code AS ingredient_code,
               i.name AS ingredient_name,
               i.unit,
               r.qty_per_100 * %(bottles)s / 100  AS qty
        FROM recipe_items r
        JOIN ingredients i ON i.id = r.ingredient_id
        WHERE r.potion_id = %(potion_id)s
        ORDER BY i.code
    """
    items = conn.execute(items_sql, {"potion_id": potion["id"], "bottles": bottles}).fetchall()
    return {"code": potion["code"], "name": potion["name"], "bottles": bottles, "items": items}


# 第 3 題：每個材料批號還剩多少
@router.get("/ingredient-lots/stock", summary="第 3 題：材料庫存")
def list_stock(conn:Conn, ingredient: str | None = None) -> list[StockItem]:
    sql = """
        SELECT l.lot_no,
               i.name AS ingredient_name,
               i.unit,
               l.qty_received,
               coalesce(sum(m.qty), 0) AS used_qty,
               l.qty_received - coalesce(sum(m.qty), 0) AS remaining_qty
        FROM ingredient_lots l
        JOIN ingredients i ON i.id = l.ingredient_id
        LEFT JOIN material_issues m ON m.ingredient_lot_id = l.id
        WHERE (%(ingredient)s::text IS NULL OR i.code = %(ingredient)s)
        GROUP BY l.id, i.id
        ORDER BY l.lot_no
    """
    return conn.execute(sql, {"ingredient": ingredient}).fetchall()


# 第 4 題：找出投料當天已經過期的材料
@router.get("/quality/expired-issues", summary="第 4 題：過期投料")
def list_expired_issues(conn: Conn) -> list[dict]:
    sql = """
        SELECT w.wo_no,
               l.lot_no,
               i.name AS ingredient_name,
               l.expires_on,
               (m.issued_at AT TIME ZONE 'Asia/Taipei')::date AS issued_on,
               (m.issued_at AT TIME ZONE 'Asia/Taipei')::date - l.expires_on AS days_expired
        FROM material_issues m
        JOIN work_orders w ON w.id = m.work_order_id
        JOIN ingredient_lots l ON l.id = m.ingredient_lot_id
        JOIN ingredients i ON i.id = l.ingredient_id
        WHERE (m.issued_at AT TIME ZONE 'Asia/Taipei')::date > l.expires_on
        ORDER BY w.wo_no, l.lot_no
    """
    return conn.execute(sql).fetchall()


# 第 5 題：封印或解除封印一個批號
@router.patch("/ingredient-lots/{lot_no}/status", summary="第 5 題：封印材料")
def update_lot_status(lot_no: str, body: LotStatusUpdate, conn: Conn):
    sql = """
        UPDATE ingredient_lots
        SET status = %(status)s
        WHERE lot_no = %(lot_no)s
        RETURNING lot_no, status
    """
    lot = conn.execute(sql, {"status": body.status, "lot_no": lot_no}).fetchone()
    if lot is None:
        raise HTTPException(404, f"找不到批號 {lot_no}")
    return lot
