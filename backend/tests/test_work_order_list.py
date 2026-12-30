import pytest


def query(client, params=""):
    res = client.get(f"/work-orders?{params}")
    assert res.status_code == 200, res.text
    return res.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "work_orders": 12}


def test_overdue_order_and_days(client):
    data = query(client, "overdue=true&as_of=2027-01-08")
    assert [(i["wo_no"], i["days_overdue"]) for i in data["items"]] == [
        ("WO-009", 2),
        ("WO-007", 1),
        ("WO-012", 1),
    ]


@pytest.mark.parametrize(
    ("params", "total"),
    [
        ("", 12),
        ("overdue=true&as_of=2027-01-09", 4),  # 多了 1/8 到期的 WO-010
        ("overdue=true&status=completed&as_of=2027-01-08", 0),
        ("cauldron=C2", 5),
        ("due_from=2027-01-04&due_to=2027-01-06", 5),
    ],
)
def test_filters(client, params, total):
    assert query(client, params)["total"] == total


def test_total_is_counted_before_paging(client):
    data = query(client, "limit=5&offset=10")
    assert data["total"] == 12
    assert len(data["items"]) == 2


@pytest.mark.parametrize("params", ["status=sleeping", "limit=101", "due_from=tomorrow", "colour=red"])
def test_bad_params_return_422(client, params):
    assert client.get(f"/work-orders?{params}").status_code == 422
