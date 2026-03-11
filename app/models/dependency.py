"""
Dependency ORM model.
Represents a directed edge in the dependency graph between two packages.
Used by the risk engine's graph analysis to propagate risk scores.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from config.database import Base


class Dependency(Base):
    __tablename__ = "dependencies"
    __table_args__ = (
        UniqueConstraint("dependent_id", "dependency_name", "ecosystem", name="uq_dep_edge"),
    )

    id = Column(Integer, primary_key=True, index=True)
    # The package that declares this dependency
    dependent_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    # The name of the required package (may not be in our monitored set)
    dependency_name = Column(String(256), nullable=False, index=True)
    ecosystem = Column(String(32), nullable=False)
    version_constraint = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    dependent = relationship("Package", foreign_keys=[dependent_id])
