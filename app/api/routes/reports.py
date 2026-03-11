"""
Reports routes — generate summary and export scan result data.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.api.dependencies import get_db
from app.repositories.scan_result_repo import ScanResultRepository

router = APIRouter()


@router.get("/summary", summary="Get scan summary statistics")
async def get_summary(db: AsyncSession = Depends(get_db)):
    repo = ScanResultRepository(db)
    return await repo.get_summary_stats()


@router.get("/timeline", summary="Scan results grouped by date")
async def get_timeline(
    start: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end: date = Query(..., description="End date (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
):
    repo = ScanResultRepository(db)
    return await repo.get_timeline(start_date=start, end_date=end)
