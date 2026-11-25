import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_api_key
from app.domain.canonical_parser import compute_payload_hash
from app.domain.models.batch import Batch
from app.domain.models.manufacturer import Manufacturer
from app.domain.models.product import Product
from app.domain.schemas.batch import BatchIngestRequest, BatchIngestResponse

router = APIRouter()


@router.post("/ingest/batches", response_model=BatchIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_batch(
    payload: BatchIngestRequest,
    mfg: Manufacturer = Depends(verify_api_key),
    db: Session = Depends(get_db),
):
    if mfg.id != payload.manufacturer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manufacturer ID does not match API Key credentials",
        )

    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        # Auto-provision basic product entry for demo ingest if product ID doesn't exist
        product = Product(
            id=payload.product_id,
            manufacturer_id=mfg.id,
            regulatory_id=payload.registration_number or "REG-PENDING",
            display_name=f"Product {payload.product_id}",
            brand_name="Generic",
            reference_image_url=payload.reference_image_url,
        )
        db.add(product)
        db.commit()

    payload_hash = compute_payload_hash(payload.qr_payload)

    # Check if batch exists
    existing_batch = db.query(Batch).filter(Batch.qr_payload_hash == payload_hash).first()
    if existing_batch:
        existing_batch.expiry_date = payload.expiry_date
        existing_batch.mfg_date = payload.mfg_date
        existing_batch.registration_number = payload.registration_number or existing_batch.registration_number
        existing_batch.status = "active"
        db.commit()
        return BatchIngestResponse(
            batch_id=existing_batch.id,
            status="active",
            message="Batch updated successfully",
        )

    batch_id = str(uuid.uuid4())
    new_batch = Batch(
        id=batch_id,
        manufacturer_id=mfg.id,
        product_id=product.id,
        batch_number=payload.batch_number,
        registration_number=payload.registration_number,
        mfg_date=payload.mfg_date,
        expiry_date=payload.expiry_date,
        status="active",
        qr_payload_hash=payload_hash,
        qr_payload=payload.qr_payload,
        created_at=datetime.now(timezone.utc),
    )
    db.add(new_batch)
    db.commit()

    return BatchIngestResponse(
        batch_id=batch_id,
        status="active",
        message="Batch registered successfully",
    )
