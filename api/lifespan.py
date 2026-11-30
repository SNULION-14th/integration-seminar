from contextlib import asynccontextmanager

import redis.asyncio as redis

from database import engine
from models import Base
from search_service import SearchService
from settings import Settings


@asynccontextmanager
async def lifespan(app):
    settings = Settings()
    app.state.search = SearchService(settings.elasticsearch_url)
    app.state.redis = redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password,
        decode_responses=False,
        socket_connect_timeout=0.5,
        socket_timeout=0.5,
    )
    try:
        try:
            await app.state.redis.ping()
        except Exception:
            await app.state.redis.aclose()
            app.state.redis = None

        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        yield
    finally:
        if app.state.redis is not None:
            await app.state.redis.aclose()
        app.state.search.close()
        await engine.dispose()
