"""
FastAPI dependency injection: database sessions, auth guards, etc.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from config.database import SessionLocal


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yields an async database session per request."""
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
