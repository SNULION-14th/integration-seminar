import asyncio

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker


def prepare_test_app():
    """Create an app backed by an in-memory SQLite DB and a dummy search service."""
    import database
    import main
    from models import Base
    from routes import items as item_routes

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    testing_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    database.engine = engine
    database.AsyncSessionLocal = testing_session
    item_routes.AsyncSessionLocal = testing_session

    async def create_schema():
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    asyncio.run(create_schema())

    class DummySearch:
        def __init__(self):
            self.store = {}

        def index_item(self, item_id: int, doc: dict):
            self.store[item_id] = doc

        def search_items(self, query: str):
            normalized_query = query.lower()
            return [
                {"_id": item_id, "_source": doc}
                for item_id, doc in self.store.items()
                if normalized_query in doc["title"].lower()
                or normalized_query in (doc.get("description") or "").lower()
            ]

        def close(self):
            pass

    app = main.app
    app.state.search = DummySearch()
    app.state.redis = None
    return app
