from fastapi.testclient import TestClient
from tests.helper import prepare_test_app

app = prepare_test_app()
client = TestClient(app)


def test_docs_available():
    resp = client.get("/openapi.json")
    assert resp.status_code == 200


def test_create_and_search_item():
    resp = client.post("/items", data={"title": "pytest", "description": "demo"})
    assert resp.status_code == 201
    created = resp.json()

    search = client.get("/search", params={"query": "pytest"})
    assert search.status_code == 200
    assert any(item["id"] == created["id"] for item in search.json()["results"])


def test_list_items_latest_first():
    first = client.post("/items", data={"title": "older"}).json()
    second = client.post("/items", data={"title": "newer"}).json()

    resp = client.get("/items")
    assert resp.status_code == 200
    ids = [item["id"] for item in resp.json()["results"]]
    assert ids.index(second["id"]) < ids.index(first["id"])
