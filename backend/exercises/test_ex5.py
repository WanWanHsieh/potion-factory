import pytest

URL = "/ingredient-lots/DRG-702/status"


@pytest.fixture
def restore(client):
    """測試結束後改回原狀，才不會影響遊戲。"""
    yield
    client.patch(URL, json={"status": "released"})


def test_change_is_saved(client, restore):
    res = client.patch(URL, json={"status": "quarantined"})
    assert res.status_code == 200, res.text
    assert res.json() == {"lot_no": "DRG-702", "status": "quarantined"}
    # 用另一支 API 再查一次，確認真的寫進資料庫
    assert client.get("/lots/DRG-702/trace").json()["status"] == "quarantined"


def test_bad_status(client):
    assert client.patch(URL, json={"status": "eaten"}).status_code == 422


def test_unknown_lot(client):
    res = client.patch("/ingredient-lots/DRG-999/status", json={"status": "released"})
    assert res.status_code == 404
