"""
Package ORM model and Pydantic schemas.
Represents a software package registered for supply chain monitoring.
"""

import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum as SAEnum
from sqlalchemy.orm import relationship
from pydantic import BaseModel, field_validator

from config.database import Base


class Ecosystem(str, enum.Enum):
    PYPI = "pypi"
    NPM = "npm"
    MAVEN = "maven"
    NUGET = "nuget"
    RUBYGEMS = "rubygems"


class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False, index=True)
    ecosystem = Column(SAEnum(Ecosystem), nullable=False)
    current_version = Column(String(64), nullable=True)
    repository_url = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    scan_results = relationship("ScanResult", back_populates="package", cascade="all, delete")
    alerts = relationship("Alert", back_populates="package", cascade="all, delete")


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class PackageCreate(BaseModel):
    name: str
    ecosystem: Ecosystem
    repository_url: str | None = None

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Package name must not be empty.")
        return v


class PackageRead(BaseModel):
    id: int
    name: str
    ecosystem: Ecosystem
    current_version: str | None
    repository_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
