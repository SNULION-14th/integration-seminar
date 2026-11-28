from contextlib import asynccontextmanager

import redis.asyncio as redis

if __package__:
    from .database import engine
    from .models import Base
    from .search_service import SearchService
    from .settings import Settings
else:  # Support `uvicorn main:app` from inside api/ and Docker.
    from database import engine
    from models import Base
    from search_service import SearchService
    from settings import Settings


@asynccontextmanager
async def lifespan(app):
    settings = Settings()
    app.state.search = SearchService()
    app.state.redis = None

    try:
        redis_client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_password,
            decode_responses=False,
            socket_connect_timeout=0.1,
            socket_timeout=0.1,
        )
        await redis_client.ping()
        app.state.redis = redis_client
    except Exception as error:
        print(f"Redis 연결 실패: {error}")
        if "redis_client" in locals():
            await redis_client.aclose()

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    try:
        yield
    finally:
        app.state.search.close()
        if app.state.redis is not None:
            await app.state.redis.aclose()
