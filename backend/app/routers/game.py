"""關卡判定：比對玩家的召回令和正確答案，決定結局。"""

from fastapi import APIRouter, HTTPException

from app.db import Conn
from app.routers.lots import find_trace
from app.schemas import CaseAnswer, CaseResult, RecallSummary

router = APIRouter(prefix="/cases")

# 資料庫只存元凶批號，不存完整答案。召回範圍由追溯查詢算出來，
# 以後假資料改了，答案也會自動跟著變。
CULPRIT_SQL = """
SELECT l.lot_no
FROM game_cases c
JOIN ingredient_lots l ON l.id = c.culprit_lot_id
WHERE c.id = %(case_id)s
"""

NOT_FINISHED = {"planned", "brewing", "on_hold"}


def judge(answer: CaseAnswer, correct: CaseAnswer) -> CaseResult:
    """純粹的比對，不碰資料庫，所以很容易測試。"""

    def items(a: CaseAnswer) -> set[str]:
        # 集合會自動去掉重複，還能用減號找差異
        return {a.quarantine_lot, *a.potion_lots, *a.stop_work_orders}

    missed = len(items(correct) - items(answer))  # 該選但沒選
    extra = len(items(answer) - items(correct))  # 不該選但選了
    # 同時有遺漏和多選時算 missed，因為客人的安全優先
    result = "missed" if missed else "excess" if extra else "perfect"
    return CaseResult(result=result, missed_count=missed, extra_count=extra)


@router.post("/{case_id}/answer", tags=["2. 遊戲"], summary="送出召回令，判定結局")
def submit_answer(case_id: int, answer: CaseAnswer, conn: Conn) -> CaseResult:
    # 參數名稱出現在網址裡，就從網址拿（case_id）；
    # 型別是 Pydantic 模型，就從 request body 的 JSON 拿（answer）。
    culprit = conn.execute(CULPRIT_SQL, {"case_id": case_id}).fetchone()
    if culprit is None:
        raise HTTPException(404, f"找不到關卡 {case_id}")

    trace = find_trace(conn, culprit["lot_no"])
    correct = CaseAnswer(
        quarantine_lot=trace.lot_no,
        potion_lots=[pl.lot_no for wo in trace.work_orders for pl in wo.potion_lots],
        stop_work_orders=[wo.wo_no for wo in trace.work_orders if wo.status in NOT_FINISHED],
    )

    result = judge(answer, correct)
    if result.result == "perfect":  # 其他結局不給瓶數，避免洩漏答案
        s = trace.summary
        result.summary = RecallSummary(
            bottles_total=s.bottles_total,
            bottles_shipped=s.bottles_shipped,
            bottles_in_stock=s.bottles_in_stock,
        )
    return result
