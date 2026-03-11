"""
Alert ORM model and Pydantic schemas.
An alert is raised when the risk engine flags a package version as suspicious.
"""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, ForeignKey, Enum as SAEnum, Text
from sqlalchemy.orm import relationship
from pydantic import BaseModel

from config.database import Base


class AlertSeverity(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    package_version = Column(String(64), nullable=False)
    severity = Column(SAEnum(AlertSeverity), nullable=False, index=True)
    risk_score = Column(Float, nullable=False, default=0.0)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    acknowledged = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    acknowledged_at = Column(DateTime, nullable=True)

    package = relationship("Package", back_populates="alerts")


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class AlertRead(BaseModel):
    id: int
    package_id: int
    package_version: str
    severity: AlertSeverity
    risk_score: float
    title: str
    description: str | None
    acknowledged: bool
    created_at: datetime
    acknowledged_at: datetime | None

    model_config = {"from_attributes": True}
