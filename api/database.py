if __package__:
    from .settings import Settings
else:  # Support running from inside api/ with `uvicorn main:app`.
    from settings import Settings

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

settings = Settings()
DATABASE_URL = settings.async_database_url

engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
AsyncSessionLocal = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
