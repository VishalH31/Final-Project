import json
from datetime import date
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.domain.models.batch import Batch
from app.domain.models.manufacturer import Manufacturer
from app.domain.models.product import Product


class PostgresRegistryAdapter:

    def __init__(self, db: Session):
        self.db = db

    def lookup_batch(
        self,
        payload_hash: str,
        batch_number: Optional[str] = None,
        product_id: Optional[str] = None,
    ) -> Tuple[str, Optional[Batch], Optional[Product], Optional[Manufacturer]]:
        """
        Looks up batch & product in authoritative database.

        Returns:
          - registry_status: 'registered', 'expired', 'revoked', or 'unknown'
          - batch record
          - product record
          - manufacturer record
        """
        # 1. Primary lookup by payload hash
        batch = self.db.query(Batch).filter(Batch.qr_payload_hash == payload_hash).first()

        # 2. Fallback lookup by batch_number if payload hash was not matched directly
        if not batch and batch_number:
            batch = self.db.query(Batch).filter(Batch.batch_number == batch_number).first()

        if not batch:
            return "unknown", None, None, None

        product = self.db.query(Product).filter(Product.id == batch.product_id).first()
        manufacturer = (
            self.db.query(Manufacturer).filter(Manufacturer.id == batch.manufacturer_id).first()
        )

        # Check batch status
        if batch.status == "revoked":
            return "revoked", batch, product, manufacturer

        today = date.today()
        if batch.expiry_date and batch.expiry_date < today:
            return "expired", batch, product, manufacturer

        return "registered", batch, product, manufacturer
