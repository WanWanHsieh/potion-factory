import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    # 用 with 才會執行 lifespan，連線池才會打開
    with TestClient(app) as c:
        yield c
