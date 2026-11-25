import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Date, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Batch(Base):
    __tablename__ = "batch"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    manufacturer_id = Column(String(64), ForeignKey("manufacturer.id"), nullable=False)
    product_id = Column(String(64), ForeignKey("product.id"), nullable=False)
    batch_number = Column(String(128), nullable=False, index=True)
    registration_number = Column(String(128), nullable=True)
    mfg_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=False)
    status = Column(String(32), default="active", nullable=False)  # active, revoked, expired
    qr_payload_hash = Column(String(128), nullable=False, index=True)
    qr_payload = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    manufacturer = relationship("Manufacturer", back_populates="batches")
    product = relationship("Product", back_populates="batches")
    scans = relationship("Scan", back_populates="batch")
