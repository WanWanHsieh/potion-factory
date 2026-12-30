import pytest
from fastapi import HTTPException

from app import db
from app.routers.levels import GAME_TODAY, find_waiting_orders, submit_planning
from app.schemas import PlanningAnswer

MIXUP = {"missing": "MOON", "wrong": "SUN"}
PLANNING = {"shortage_wo": "WO-012", "first_wo": "WO-009"}


def submit(client, case_id, answer):
    res = client.post(f"/cases/{case_id}/answer", json=answer)
    assert res.status_code == 200, res.text
    return res.json()


@pytest.mark.parametrize(("case_id", "answer"), [(2, MIXUP), (3, PLANNING)])
def test_correct_answer_gets_lesson(client, case_id, answer):
    data = submit(client, case_id, answer)
    assert data["correct"] is True
    assert data["lesson"] is not None


@pytest.mark.parametrize(
    ("case_id", "answer", "feedback"),
    [
        (2, MIXUP | {"missing": "DEW"}, ["忘了投的材料：再想想", "投錯的材料：答對了"]),
        (2, {"missing": "SUN", "wrong": "MOON"}, ["忘了投的材料：再想想", "投錯的材料：再想想"]),
        (3, PLANNING | {"first_wo": "WO-011"}, ["缺料的熬製單：答對了", "要先做的熬製單：再想想"]),
        (3, PLANNING | {"shortage_wo": "WO-009"}, ["缺料的熬製單：再想想", "要先做的熬製單：答對了"]),
    ],
)
def test_wrong_answer_never_leaks_lesson(client, case_id, answer, feedback):
    assert submit(client, case_id, answer) == {"correct": False, "feedback": feedback, "lesson": None}


def test_waiting_orders_materials(client):
    orders = {o["wo_no"]: o for o in client.get("/planning/waiting-orders").json()}
    assert list(orders) == ["WO-009", "WO-011", "WO-012"]
    need = {
        wo: {m["ingredient_name"]: (m["need_qty"], m["stock_qty"]) for m in o["materials"]}
        for wo, o in orders.items()
    }
    # 四葉草已經投過，不會再列出來
    assert need["WO-009"] == {"晨露": (2000, 3600), "日光草": (300, 1200)}
    # 月光草 MOON-701 還有剩，但已經過期，所以庫存只算 MOON-702
    assert need["WO-012"] == {"晨露": (4000, 3600), "月光草": (1000, 1500), "鳳凰羽": (20, 70)}


@pytest.mark.parametrize("case_id", [1, 2, 3])
def test_three_hints_per_level(client, case_id):
    hints = [client.get(f"/cases/{case_id}/hints/{step}").json() for step in (1, 2, 3)]
    assert [(h["step"], h["total"]) for h in hints] == [(1, 3), (2, 3), (3, 3)]


@pytest.mark.parametrize("path", ["/cases/1/hints/0", "/cases/1/hints/4", "/cases/9/hints/1"])
def test_unknown_hint(client, path):
    assert client.get(path).status_code == 404


# 提示的答案是寫死的文字，確認裡面有正確答案。正確答案和資料是否一致，由上面的判定測試確認
def test_last_hint_matches_answer(client):
    last = lambda case_id: client.get(f"/cases/{case_id}/hints/3").json()["text"]
    assert all(x in last(1) for x in ("DRG-702", "FLY-001", "FLY-002", "INVIS-001", "WO-007"))
    assert "忘了投的是月光草，投錯的是日光草" in last(2)
    assert "缺料的是 WO-012" in last(3) and "先做 WO-009" in last(3)


@pytest.fixture
def conn(client):
    """可以改資料的連線。測試結束就 rollback，資料庫會恢復原樣。"""
    with db.pool.connection() as c:
        yield c
        c.rollback()


def test_quarantined_lot_is_not_stock(conn):
    def sun_stock():
        order = next(o for o in find_waiting_orders(conn, GAME_TODAY) if o.wo_no == "WO-009")
        return next(m.stock_qty for m in order.materials if m.ingredient_name == "日光草")

    assert sun_stock() == 1200
    conn.execute("UPDATE ingredient_lots SET status = 'quarantined' WHERE lot_no LIKE 'SUN-%'")
    assert sun_stock() == 0


def test_every_order_short(conn):
    conn.execute("UPDATE ingredient_lots SET status = 'quarantined' WHERE lot_no LIKE 'DEW-%'")
    with pytest.raises(HTTPException) as e:
        submit_planning(PlanningAnswer(**PLANNING), conn)
    assert e.value.status_code == 409
