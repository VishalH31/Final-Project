import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Float, JSON, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Scan(Base):
    __tablename__ = "scan"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    batch_id = Column(String(64), ForeignKey("batch.id"), nullable=True)
    scanned_payload = Column(Text, nullable=False)
    device_hash = Column(String(128), nullable=True)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    batch = relationship("Batch", back_populates="scans")
    verdict = relationship("Verdict", back_populates="scan", uselist=False)
    images = relationship("ScanImage", back_populates="scan")


class Verdict(Base):
    __tablename__ = "verdict"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id = Column(String(64), ForeignKey("scan.id"), nullable=False, unique=True)
    status = Column(String(32), nullable=False)  # genuine, suspicious, cannot_verify
    confidence = Column(Float, nullable=False)
    reason_codes = Column(JSON, nullable=False)
    signal_snapshot = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    scan = relationship("Scan", back_populates="verdict")


class ScanImage(Base):
    __tablename__ = "scan_image"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id = Column(String(64), ForeignKey("scan.id"), nullable=False)
    image_url = Column(Text, nullable=False)
    image_type = Column(String(32), default="label")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    scan = relationship("Scan", back_populates="images")
