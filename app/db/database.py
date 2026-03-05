from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

async_db_url = settings.DATABASE_URL.replace(
    'postgresql://', 'postgresql+asyncpg://')

engine = create_async_engine(
    async_db_url,
    echo=settings.DEBUG,
    future=True
)

AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()


async def get_db():
    """DI для прокидывания сессий"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
