"""
Package repository — persistence operations for monitored packages.
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.package import Package, PackageCreate, Ecosystem
from app.repositories.base import BaseRepository


class PackageRepository(BaseRepository[Package]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Package, db)

    async def get_by_name_and_ecosystem(
        self, name: str, ecosystem: Ecosystem
    ) -> Optional[Package]:
        result = await self.db.execute(
            select(Package).where(Package.name == name, Package.ecosystem == ecosystem)
        )
        return result.scalar_one_or_none()

    async def create(self, payload: PackageCreate) -> Package:
        pkg = Package(
            name=payload.name,
            ecosystem=payload.ecosystem,
            repository_url=payload.repository_url,
        )
        self.db.add(pkg)
        await self.db.commit()
        await self.db.refresh(pkg)
        return pkg

    async def update_version(self, package_id: int, version: str) -> Optional[Package]:
        pkg = await self.get_by_id(package_id)
        if not pkg:
            return None
        pkg.current_version = version
        await self.db.commit()
        await self.db.refresh(pkg)
        return pkg
