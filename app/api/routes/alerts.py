"""
Alert routes — query and acknowledge supply chain threat alerts.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.api.dependencies import get_db
from app.repositories.alert_repo import AlertRepository
from app.models.alert import AlertRead, AlertSeverity

router = APIRouter()


@router.get("/", response_model=List[AlertRead], summary="List all alerts")
async def list_alerts(
    severity: Optional[AlertSeverity] = Query(None, description="Filter by severity level"),
    acknowledged: Optional[bool] = Query(None, description="Filter by acknowledgement status"),
    db: AsyncSession = Depends(get_db),
):
    repo = AlertRepository(db)
    return await repo.get_all(severity=severity, acknowledged=acknowledged)


@router.get("/{alert_id}", response_model=AlertRead, summary="Get alert by ID")
async def get_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    repo = AlertRepository(db)
    alert = await repo.get_by_id(alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")
    return alert


@router.patch("/{alert_id}/acknowledge", response_model=AlertRead,
              summary="Acknowledge an alert")
async def acknowledge_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    repo = AlertRepository(db)
    alert = await repo.acknowledge(alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")
    return alert
