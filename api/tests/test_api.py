from fastapi.testclient import TestClient
from tests.helper import prepare_test_app

app = prepare_test_app()
client = TestClient(app)


def test_docs_available():
    response = client.get("/openapi.json")
    assert response.status_code == 200


def test_create_search_and_list_items():
    response = client.post("/items/", data={"title": "pytest", "description": "demo"})
    assert response.status_code == 201
    created = response.json()

    search = client.get("/search/", params={"query": "pytest"})
    assert search.status_code == 200
    assert any(item["id"] == created["id"] for item in search.json()["results"])

    listing = client.get("/items/")
    assert listing.status_code == 200
    assert listing.json()[0]["id"] == created["id"]
