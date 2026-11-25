import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Product(Base):
    __tablename__ = "product"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    manufacturer_id = Column(String(64), ForeignKey("manufacturer.id"), nullable=False)
    regulatory_id = Column(String(128), nullable=False)
    display_name = Column(String(255), nullable=False)
    brand_name = Column(String(128), nullable=True)
    reference_image_url = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    manufacturer = relationship("Manufacturer", back_populates="products")
    batches = relationship("Batch", back_populates="product")
    label_references = relationship("LabelReference", back_populates="product")


class LabelReference(Base):
    __tablename__ = "label_reference"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(64), ForeignKey("product.id"), nullable=False)
    image_url = Column(Text, nullable=False)
    layout_embedding = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    product = relationship("Product", back_populates="label_references")
