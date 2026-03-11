"""
ScanResult repository — persistence operations and reporting queries.
"""

from datetime import date, datetime
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.scan_result import ScanResult, ScanStatus
from app.repositories.base import BaseRepository


class ScanResultRepository(BaseRepository[ScanResult]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(ScanResult, db)

    async def create(self, package_id: int, version: str) -> ScanResult:
        record = ScanResult(package_id=package_id, version_scanned=version)
        self.db.add(record)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def mark_completed(
        self, scan_id: int, risk_score: float, findings: dict
    ) -> ScanResult | None:
        record = await self.get_by_id(scan_id)
        if not record:
            return None
        record.status = ScanStatus.COMPLETED
        record.risk_score = risk_score
        record.findings = findings
        record.completed_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def mark_failed(self, scan_id: int, error: str) -> ScanResult | None:
        record = await self.get_by_id(scan_id)
        if not record:
            return None
        record.status = ScanStatus.FAILED
        record.error_message = error
        record.completed_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def get_summary_stats(self) -> dict:
        total_q = await self.db.execute(select(func.count(ScanResult.id)))
        risky_q = await self.db.execute(
            select(func.count(ScanResult.id)).where(ScanResult.risk_score >= 0.7)
        )
        return {
            "total_scans": total_q.scalar_one(),
            "high_risk_scans": risky_q.scalar_one(),
        }

    async def get_timeline(self, start_date: date, end_date: date) -> List[dict]:
        result = await self.db.execute(
            select(
                func.date(ScanResult.scanned_at).label("day"),
                func.count(ScanResult.id).label("count"),
                func.avg(ScanResult.risk_score).label("avg_risk"),
            )
            .where(
                ScanResult.scanned_at >= datetime.combine(start_date, datetime.min.time()),
                ScanResult.scanned_at <= datetime.combine(end_date, datetime.max.time()),
            )
            .group_by(func.date(ScanResult.scanned_at))
            .order_by(func.date(ScanResult.scanned_at))
        )
        return [{"day": str(row.day), "count": row.count, "avg_risk": row.avg_risk}
                for row in result.all()]
