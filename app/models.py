from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.database import Base

class Curator(Base):
    __tablename__ = "curators"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    department = Column(String(100), nullable=False)
    group_name = Column(String(50), unique=True, nullable=False)

    activities = relationship("ActivityLog", back_populates="curator", cascade="all, delete-orphan")

class Criterion(Base):
    __tablename__ = "criteria"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    base_points = Column(Float, nullable=False)
    weight = Column(Float, default=1.0, nullable=False)

    activities = relationship("ActivityLog", back_populates="criterion")

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    curator_id = Column(Integer, ForeignKey("curators.id"), nullable=False)
    criterion_id = Column(Integer, ForeignKey("criteria.id"), nullable=False)
    description = Column(String(500), nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    curator = relationship("Curator", back_populates="activities")
    criterion = relationship("Criterion", back_populates="activities")