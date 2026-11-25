from typing import Optional
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.rate_limit import check_rate_limit
from app.domain.models.scan import Scan, Verdict
from app.domain.schemas.verification import (
    BatchInfo,
    ProductInfo,
    VerificationResponse,
)
from app.services.verification_service import VerificationService

router = APIRouter()


@router.post("/verifications", response_model=VerificationResponse)
async def create_verification(
    request: Request,
    scanned_payload: str = Form(...),
    device_hash: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    check_rate_limit(request, device_hash)

    image_bytes = None
    if image:
        image_bytes = await image.read()

    client_ip = request.client.host if request.client else None
    service = VerificationService(db)

    return await service.verify_scan(
        scanned_payload=scanned_payload,
        image_bytes=image_bytes,
        device_hash=device_hash,
        ip_address=client_ip,
    )


@router.get("/verifications/{id}", response_model=VerificationResponse)
def get_verification(id: str, db: Session = Depends(get_db)):
    scan = db.query(Scan).filter(Scan.id == id).first()
    if not scan or not scan.verdict:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification record not found",
        )

    verdict: Verdict = scan.verdict
    batch = scan.batch
    product = batch.product if batch else None
    mfg = batch.manufacturer if batch else None

    product_info = None
    if product and mfg:
        product_info = ProductInfo(
            id=product.id,
            display_name=product.display_name,
            manufacturer_name=mfg.name,
        )

    batch_info = None
    if batch:
        batch_info = BatchInfo(
            batch_number=batch.batch_number,
            expiry_date=batch.expiry_date.isoformat(),
            status=batch.status,
        )

    return VerificationResponse(
        verification_id=scan.id,
        verdict=verdict.status,
        confidence=verdict.confidence,
        reason_codes=verdict.reason_codes,
        guidance="",
        product=product_info,
        batch=batch_info,
        signal_snapshot=verdict.signal_snapshot,
        created_at=scan.created_at.isoformat(),
    )
