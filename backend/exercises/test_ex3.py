def stock(client, params=""):
    res = client.get(f"/ingredient-lots/stock{params}")
    assert res.status_code == 200, res.text
    return res.json()


def test_one_row_per_lot(client):
    rows = stock(client)
    assert len(rows) == 12
    assert [r["lot_no"] for r in rows] == sorted(r["lot_no"] for r in rows)


def test_split_issues_are_added_up(client):
    row = next(r for r in stock(client) if r["lot_no"] == "DRG-702")
    assert row == {
        "lot_no": "DRG-702",
        "ingredient_name": "龍鱗粉",
        "unit": "g",
        "qty_received": 1000,
        "used_qty": 350,
        "remaining_qty": 650,
    }


def test_unused_lot_is_still_listed(client):
    row = next(r for r in stock(client) if r["lot_no"] == "DRG-703")
    assert (row["used_qty"], row["remaining_qty"]) == (0, 1000)


def test_filter_by_ingredient(client):
    assert [r["lot_no"] for r in stock(client, "?ingredient=DRAGON")] == ["DRG-701", "DRG-702", "DRG-703"]
