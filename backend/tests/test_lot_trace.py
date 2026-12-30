"""材料批號追溯的測試。"""


def trace(client, lot_no):
    res = client.get(f"/lots/{lot_no}/trace")
    assert res.status_code == 200, res.text
    return res.json()


def test_split_issue_is_not_double_counted(client):
    data = trace(client, "DRG-702")
    assert data["summary"] == {
        "used_qty": 350,
        "work_order_count": 3,
        "bottles_total": 200,
        "bottles_shipped": 100,
        "bottles_in_stock": 100,
    }
    assert [w["wo_no"] for w in data["work_orders"]] == ["WO-002", "WO-003", "WO-007"]


def test_brewing_order_has_no_potion_lots(client):
    wo = trace(client, "DRG-702")["work_orders"][-1]
    assert (wo["wo_no"], wo["used_qty"], wo["potion_lots"]) == ("WO-007", 50, [])


def test_moon_grass(client):
    data = trace(client, "MOON-701")
    assert [w["wo_no"] for w in data["work_orders"]] == ["WO-001", "WO-003", "WO-008"]
    assert (data["summary"]["bottles_total"], data["summary"]["bottles_shipped"]) == (300, 100)


def test_unused_lot_is_empty_not_404(client):
    data = trace(client, "DRG-703")
    assert data["work_orders"] == []
    assert set(data["summary"].values()) == {0}


def test_not_found(client):
    assert client.get("/lots/DRG-999/trace").status_code == 404
