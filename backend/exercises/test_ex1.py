def test_all_potions_sorted_by_code(client):
    res = client.get("/potions")
    assert res.status_code == 200, res.text
    assert res.json() == [
        {"code": "FLY", "name": "飛行藥水"},
        {"code": "HEAL", "name": "治療藥水"},
        {"code": "INVIS", "name": "隱形藥水"},
        {"code": "LUCK", "name": "幸運藥水"},
    ]
