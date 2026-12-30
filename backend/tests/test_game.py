import pytest

PERFECT = {
    "quarantine_lot": "DRG-702",
    "potion_lots": ["FLY-001", "FLY-002", "INVIS-001"],
    "stop_work_orders": ["WO-007"],
}


def submit(client, **changes):
    res = client.post("/cases/1/answer", json=PERFECT | changes)
    assert res.status_code == 200, res.text
    return res.json()


def test_perfect(client):
    assert submit(client) == {
        "result": "perfect",
        "missed_count": 0,
        "extra_count": 0,
        "summary": {"bottles_total": 200, "bottles_shipped": 100, "bottles_in_stock": 100},
    }


@pytest.mark.parametrize(
    ("changes", "result", "missed", "extra"),
    [
        ({"stop_work_orders": []}, "missed", 1, 0),
        ({"quarantine_lot": "CLD-701"}, "missed", 1, 1),
        ({"potion_lots": [*PERFECT["potion_lots"], "FLY-003"]}, "excess", 0, 1),
        # 同時有遺漏和多選時，算遺漏
        ({"potion_lots": ["FLY-001", "FLY-002", "FLY-003"]}, "missed", 1, 1),
    ],
)
def test_other_endings(client, changes, result, missed, extra):
    data = submit(client, **changes)
    assert (data["result"], data["missed_count"], data["extra_count"]) == (result, missed, extra)
    assert data["summary"] is None


def test_unknown_case(client):
    assert client.post("/cases/99/answer", json=PERFECT).status_code == 404


def test_spirit_cites_source_or_says_unknown(client):
    ask = lambda q: client.post("/spirit/ask", json={"question": q}).json()
    assert ask("為什麼會長尾巴？")["source"] == "咒語書〈材料異常與症狀〉"
    assert ask("今天晚餐吃什麼？")["source"] is None
    assert "DRG-702" not in ask("元凶是哪一批？")["answer"]
