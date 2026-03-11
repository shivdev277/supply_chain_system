"""
Generic base repository providing common CRUD operations via SQLAlchemy async.
All domain-specific repositories inherit from this class.
"""

from typing import Generic, TypeVar, Type, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from config.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    def __init__(self, model: Type[ModelT], db: AsyncSession) -> None:
        self.model = model
        self.db = db

    async def get_by_id(self, record_id: int) -> Optional[ModelT]:
        result = await self.db.execute(select(self.model).where(self.model.id == record_id))
        return result.scalar_one_or_none()

    async def get_all(self) -> List[ModelT]:
        result = await self.db.execute(select(self.model))
        return list(result.scalars().all())

    async def delete(self, record_id: int) -> bool:
        obj = await self.get_by_id(record_id)
        if not obj:
            return False
        await self.db.delete(obj)
        await self.db.commit()
        return True
