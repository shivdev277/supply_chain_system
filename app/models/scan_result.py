"""
ScanResult ORM model and Pydantic schemas.
Records the outcome of each scheduled or on-demand scan for a package version.
"""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, JSON, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Any

from config.database import Base


class ScanStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ScanResult(Base):
    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, index=True)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    version_scanned = Column(String(64), nullable=False)
    status = Column(SAEnum(ScanStatus), nullable=False, default=ScanStatus.PENDING, index=True)
    risk_score = Column(Float, nullable=True)
    # JSON blob containing raw heuristic signals and findings
    findings = Column(JSON, nullable=True)
    scanned_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(String(1024), nullable=True)

    package = relationship("Package", back_populates="scan_results")


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class ScanResultRead(BaseModel):
    id: int
    package_id: int
    version_scanned: str
    status: ScanStatus
    risk_score: float | None
    findings: dict[str, Any] | None
    scanned_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
