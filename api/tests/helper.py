# NOTE: 노션의 접힌 코드를 받아오지 못해, 페이지 설명(SQLite + DummySearch 모킹)을 바탕으로 작성한 버전입니다.
import os
import sys
from pathlib import Path

# api/ 디렉토리를 import 경로에 추가 (from main import app 등이 가능하도록)
API_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(API_DIR))

# Settings()가 요구하는 필수 환경변수 (CI처럼 .env가 없는 환경 대비)
os.environ.setdefault("DB_USER", "test_user")
os.environ.setdefault("DB_PASSWORD", "test_password")
os.environ.setdefault("DB_NAME", "test_db")
os.environ.setdefault("REDIS_PASSWORD", "test_password")
# 테스트 중에는 Redis에 연결되지 않도록 존재하지 않는 호스트를 지정
os.environ["REDIS_HOST"] = "127.0.0.1"
os.environ["REDIS_PORT"] = "1"

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402


class DummySearch:
    """실제 Elasticsearch 대신 메모리에서 동작하는 가짜 검색 서비스"""

    def __init__(self):
        self.docs: dict[int, dict] = {}

    def index_item(self, item_id: int, doc: dict):
        self.docs[item_id] = doc

    def search_items(self, query: str, size: int = 20):
        q = query.lower()
        return [
            {"_id": str(i), "_source": d}
            for i, d in self.docs.items()
            if q in (d.get("title") or "").lower()
            or q in (d.get("description") or "").lower()
        ][:size]

    def close(self):
        pass


def build_app():
    """MySQL -> 인메모리 SQLite, Elasticsearch -> DummySearch로 바꾼 app을 반환"""
    import database
    import search_service

    # 실제 MySQL 대신 인메모리 SQLite 사용
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    database.engine = engine
    database.AsyncSessionLocal = sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )
    # 실제 Elasticsearch 대신 DummySearch 사용
    search_service.SearchService = DummySearch

    # 위 교체가 끝난 뒤에 import 해야 교체된 객체를 사용함
    for name in ["main", "lifespan", "routes", "routes.items", "routes.search"]:
        sys.modules.pop(name, None)
    from main import app

    return app
