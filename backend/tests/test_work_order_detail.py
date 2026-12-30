"""單一熬製單的測試。"""


def materials(client, wo_no):
    res = client.get(f"/work-orders/{wo_no}")
    assert res.status_code == 200, res.text
    return {m["ingredient_code"]: m for m in res.json()["materials"]}


def test_wrong_ingredient(client):
    m = materials(client, "WO-005")
    assert {code: x["result"] for code, x in m.items()} == {
        "MOON": "short",
        "SUN": "unplanned",
        "PHOENIX": "ok",
        "DEW": "ok",
    }
    assert m["MOON"]["lots"] == []
    assert m["SUN"]["required_qty"] == 0


def test_same_lot_issued_twice_is_one_row(client):
    dragon = materials(client, "WO-003")["DRAGON"]
    assert (dragon["issued_qty"], dragon["result"]) == (100, "ok")
    assert dragon["lots"] == [{"lot_no": "DRG-702", "qty": 100}]


def test_two_lots_of_one_ingredient(client):
    dragon = materials(client, "WO-007")["DRAGON"]
    assert (dragon["issued_qty"], dragon["result"]) == (200, "ok")
    assert {lot["lot_no"]: lot["qty"] for lot in dragon["lots"]} == {"DRG-701": 150, "DRG-702": 50}


def test_not_enough_material(client):
    m = materials(client, "WO-009")
    assert (m["DEW"]["result"], m["SUN"]["result"], m["CLOVER"]["result"]) == ("short", "short", "ok")
    assert [x["result"] for x in materials(client, "WO-011").values()] == ["short"] * 4


def test_potion_lots(client):
    lots = client.get("/work-orders/WO-002").json()["potion_lots"]
    assert [x["lot_no"] for x in lots] == ["FLY-001", "FLY-002"]


def test_not_found(client):
    assert client.get("/work-orders/WO-999").status_code == 404
