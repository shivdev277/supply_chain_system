"""
Alert repository — persistence and query operations for threat alerts.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.alert import Alert, AlertSeverity
from app.repositories.base import BaseRepository


class AlertRepository(BaseRepository[Alert]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Alert, db)

    async def get_all(
        self,
        severity: Optional[AlertSeverity] = None,
        acknowledged: Optional[bool] = None,
    ) -> List[Alert]:
        query = select(Alert)
        if severity is not None:
            query = query.where(Alert.severity == severity)
        if acknowledged is not None:
            query = query.where(Alert.acknowledged == acknowledged)
        query = query.order_by(Alert.created_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def acknowledge(self, alert_id: int) -> Optional[Alert]:
        alert = await self.get_by_id(alert_id)
        if not alert:
            return None
        alert.acknowledged = True
        alert.acknowledged_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(alert)
        return alert

    async def create_alert(
        self,
        package_id: int,
        version: str,
        severity: AlertSeverity,
        risk_score: float,
        title: str,
        description: str,
    ) -> Alert:
        alert = Alert(
            package_id=package_id,
            package_version=version,
            severity=severity,
            risk_score=risk_score,
            title=title,
            description=description,
        )
        self.db.add(alert)
        await self.db.commit()
        await self.db.refresh(alert)
        return alert
