import pytest


def test_amount_follows_bottles(client):
    res = client.get("/potions/FLY/recipe?bottles=250")
    assert res.status_code == 200, res.text
    assert res.json() == {
        "code": "FLY",
        "name": "飛行藥水",
        "bottles": 250,
        "items": [
            {"ingredient_code": "CLOUD", "ingredient_name": "雲絮", "unit": "g", "qty": 750},
            {"ingredient_code": "DEW", "ingredient_name": "晨露", "unit": "ml", "qty": 3750},
            {"ingredient_code": "DRAGON", "ingredient_name": "龍鱗粉", "unit": "g", "qty": 500},
        ],
    }


def test_default_is_100_bottles(client):
    data = client.get("/potions/HEAL/recipe").json()
    assert data["bottles"] == 100
    assert [i["qty"] for i in data["items"]] == [2000, 500, 10]


@pytest.mark.parametrize("bottles", ["0", "-5", "many"])
def test_bad_bottles(client, bottles):
    assert client.get(f"/potions/FLY/recipe?bottles={bottles}").status_code == 422


def test_unknown_potion(client):
    assert client.get("/potions/COFFEE/recipe").status_code == 404
