import asyncio
from datetime import datetime

from fastapi.testclient import TestClient
from tests.helper import prepare_test_app


def test_list_items_reads_database_and_sorts_latest_first():
    app = prepare_test_app()
    from database import AsyncSessionLocal
    from models import DashboardItem
    from sqlalchemy import delete

    async def seed():
        async with AsyncSessionLocal() as session:
            await session.execute(delete(DashboardItem))
            session.add_all(
                [
                    DashboardItem(id=2, title="older", created_at=datetime(2026, 1, 1)),
                    DashboardItem(id=1, title="newer", created_at=datetime(2026, 2, 1)),
                    DashboardItem(id=3, title="tie", created_at=datetime(2026, 2, 1)),
                ]
            )
            await session.commit()

    asyncio.run(seed())
    # 검색 서비스가 없어도 MySQL 조회 경로로 전체 데이터를 반환한다.
    app.state.search = None
    with_client = TestClient(app)
    response = with_client.get("/items/")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [3, 1, 2]
    assert response.json()[0]["image_path"] is None


def test_empty_list():
    app = prepare_test_app()
    assert TestClient(app).get("/items/").json() == []
