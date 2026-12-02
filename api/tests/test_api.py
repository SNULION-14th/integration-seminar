import os

import pytest
from fastapi.testclient import TestClient
from helper import build_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    # 업로드 파일이 실제 api/uploads에 쌓이지 않도록 임시 디렉토리에서 실행
    monkeypatch.chdir(tmp_path)
    os.makedirs("uploads", exist_ok=True)
    app = build_app()
    with TestClient(app) as c:  # with 블록 진입 시 lifespan 실행
        yield c


def test_create_item_without_image(client):
    res = client.post("/items/", data={"title": "Hello", "description": "No image"})
    assert res.status_code == 201
    body = res.json()
    assert body["id"] == 1
    assert body["title"] == "Hello"
    assert body["image_path"] is None


def test_create_item_with_image(client):
    res = client.post(
        "/items/",
        data={"title": "With image", "description": "Sample"},
        files={"image": ("cat.png", b"\x89PNG fake", "image/png")},
    )
    assert res.status_code == 201
    path = res.json()["image_path"]
    assert path.startswith("uploads/") and path.endswith(".png")
    assert os.path.exists(path)


def test_create_item_requires_title(client):
    res = client.post("/items/", data={"description": "no title"})
    assert res.status_code == 422


def test_search(client):
    client.post("/items/", data={"title": "도커 세미나", "description": "고래"})
    client.post("/items/", data={"title": "Redis", "description": "cache"})

    res = client.get("/search/", params={"query": "도커"})
    assert res.status_code == 200
    results = res.json()["results"]
    assert len(results) == 1
    assert results[0]["title"] == "도커 세미나"

    res = client.get("/search/", params={"query": "없는검색어"})
    assert res.json()["results"] == []


def test_list_items_latest_first(client):
    assert client.get("/items/").json()["results"] == []

    for title in ["first", "second", "third"]:
        client.post("/items/", data={"title": title, "description": "d"})

    res = client.get("/items/")
    assert res.status_code == 200
    titles = [item["title"] for item in res.json()["results"]]
    assert titles == ["third", "second", "first"]
