def test_only_wo_008_used_expired_material(client):
    res = client.get("/quality/expired-issues")
    assert res.status_code == 200, res.text
    assert res.json() == [
        {
            "wo_no": "WO-008",
            "lot_no": "MOON-701",
            "ingredient_name": "月光草",
            "expires_on": "2027-01-05",
            "issued_on": "2027-01-07",
            "days_expired": 2,
        }
    ]
