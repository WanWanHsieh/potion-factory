"""匯出瀏覽器展示版要用的資料：frontend/src/demo-data.json。

GitHub Pages 不能執行 Python 和 PostgreSQL，所以先把遊戲會用到的 API 回應存成 JSON。
答案和判定都由這裡的 API 算出來，前端不必另外寫一份。
改過假資料、提示或判定規則後，重新執行 init_db.py，再執行這個檔案。
"""

import json
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.testclient import TestClient

from app import db
from app.main import app
from app.routers.game import CULPRIT_SQL, NOT_FINISHED
from app.spellbook import SPELLBOOK

OUTPUT = ROOT / "frontend" / "src" / "demo-data.json"
TODAY = "2027-01-08"  # 故事中的今天，和 frontend/src/case1.ts 相同


def main() -> None:
    with TestClient(app) as client:

        def get(path: str):
            res = client.get(path)
            res.raise_for_status()
            return res.json()

        def judge_all(level: int, first: str, second: str, firsts: list[str], seconds: list[str]) -> dict:
            """把每一種選法都送出一次，記下判定結果。鍵是「第一個答案|第二個答案」。"""
            results = {}
            for a, b in product(firsts, seconds):
                res = client.post(f"/cases/{level}/answer", json={first: a, second: b})
                res.raise_for_status()
                results[f"{a}|{b}"] = res.json()
            return results

        orders = {no: get(f"/work-orders/{no}") for no in ("WO-002", "WO-005")}
        lots = [lot["lot_no"] for m in orders["WO-002"]["materials"] for lot in m["lots"]]
        waiting = get("/planning/waiting-orders")

        # 第 1 關的選法太多，所以只存正確答案，比對規則寫在 demo.ts
        with db.pool.connection() as conn:
            culprit = conn.execute(CULPRIT_SQL, {"case_id": 1}).fetchone()["lot_no"]
        trace = get(f"/lots/{culprit}/trace")
        recall = {
            "quarantine_lot": culprit,
            "potion_lots": [p["lot_no"] for w in trace["work_orders"] for p in w["potion_lots"]],
            "stop_work_orders": [w["wo_no"] for w in trace["work_orders"] if w["status"] in NOT_FINISHED],
        }
        perfect = client.post("/cases/1/answer", json=recall).json()
        assert perfect["result"] == "perfect", perfect

        materials = orders["WO-005"]["materials"]
        required = [m["ingredient_code"] for m in materials if m["required_qty"] > 0]
        issued = [m["ingredient_code"] for m in materials if m["issued_qty"] > 0]
        wo_nos = [o["wo_no"] for o in waiting]

        data = {
            "board": get(f"/work-orders?as_of={TODAY}&due_to={TODAY}&limit=100"),
            "workOrders": orders,
            "traces": {no: get(f"/lots/{no}/trace") for no in lots},
            "waitingOrders": waiting,
            "hints": {str(c): [get(f"/cases/{c}/hints/{s}") for s in (1, 2, 3)] for c in (1, 2, 3)},
            "spellbook": [{"keywords": k, "answer": a, "source": s} for k, a, s in SPELLBOOK],
            "spiritUnknown": client.post("/spirit/ask", json={"question": "？"}).json(),
            "recall": {"answer": recall, "summary": perfect["summary"]},
            "levels": {
                "2": judge_all(2, "missing", "wrong", required, issued),
                "3": judge_all(3, "shortage_wo", "first_wo", wo_nos, wo_nos),
            },
        }

    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("完成", OUTPUT)


if __name__ == "__main__":
    main()
