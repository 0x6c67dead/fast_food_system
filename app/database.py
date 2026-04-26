from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
import os

# For development, you might want to use a real Postgres URL in a .env file
# DATABASE_URL = "postgresql+asyncpg://user:password@localhost/fastfood"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./fast_food.db")

engine = create_async_engine(DATABASE_URL, echo=True)
SessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)

# Base class moved to models/base.py

async def get_db():
    async with SessionLocal() as session:
        yield session
