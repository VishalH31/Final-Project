import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from app.domain.canonical_parser import parse_canonical_payload
from app.domain.decision.engine import evaluate_decision
from app.domain.models.scan import Scan, ScanImage, Verdict
from app.domain.registry.adapter import PostgresRegistryAdapter
from app.domain.schemas.verification import (
    BatchInfo,
    ProductInfo,
    VerificationResponse,
)
from app.services.cv_client import cv_client
from app.services.storage_service import storage_service


class VerificationService:

    def __init__(self, db: Session):
        self.db = db
        self.registry = PostgresRegistryAdapter(db)

    async def verify_scan(
        self,
        scanned_payload: str,
        image_bytes: Optional[bytes] = None,
        device_hash: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> VerificationResponse:
        # 1. Parse Payload
        parsed = parse_canonical_payload(scanned_payload)
        payload_hash = parsed["payload_hash"]
        code_integrity = parsed["code_integrity"]

        # 2. Registry Lookup
        registry_status, batch, product, manufacturer = self.registry.lookup_batch(
            payload_hash=payload_hash,
            batch_number=parsed.get("batch_number"),
            product_id=parsed.get("product_id"),
        )

        # 3. Save Image & Call CV Analysis
        image_url = None
        cv_result = {
            "label_match_score": 0.80 if code_integrity == "valid_signature" else 0.50,
            "ocr_consistency": "match" if code_integrity == "valid_signature" else "unreadable",
            "image_quality": "pass",
        }

        if image_bytes:
            image_url = await storage_service.save_image(image_bytes)
            expected_name = product.display_name if product else None
            product_id_str = product.id if product else parsed.get("product_id")
            cv_result = await cv_client.analyze_label(
                image_bytes=image_bytes,
                product_id=product_id_str,
                expected_product_name=expected_name,
            )

        # 4. Run Decision Engine
        verdict, confidence, reasons, guidance, signal_snapshot = evaluate_decision(
            registry_status=registry_status,
            code_integrity=code_integrity,
            label_match_score=cv_result.get("label_match_score", 0.50),
            ocr_consistency=cv_result.get("ocr_consistency", "unreadable"),
            image_quality=cv_result.get("image_quality", "pass"),
        )

        # 5. Audit Logging & Persistence
        scan_id = str(uuid.uuid4())
        scan_record = Scan(
            id=scan_id,
            batch_id=batch.id if batch else None,
            scanned_payload=scanned_payload,
            device_hash=device_hash,
            ip_address=ip_address,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(scan_record)

        verdict_id = str(uuid.uuid4())
        verdict_record = Verdict(
            id=verdict_id,
            scan_id=scan_id,
            status=verdict.value,
            confidence=confidence,
            reason_codes=[r.value for r in reasons],
            signal_snapshot=signal_snapshot,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(verdict_record)

        if image_url:
            scan_image = ScanImage(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                image_url=image_url,
                image_type="label",
            )
            self.db.add(scan_image)

        self.db.commit()

        # 6. Build Response DTO
        product_info = None
        if product and manufacturer:
            product_info = ProductInfo(
                id=product.id,
                display_name=product.display_name,
                manufacturer_name=manufacturer.name,
            )

        batch_info = None
        if batch:
            batch_info = BatchInfo(
                batch_number=batch.batch_number,
                expiry_date=batch.expiry_date.isoformat(),
                status=batch.status,
            )

        return VerificationResponse(
            verification_id=scan_id,
            verdict=verdict,
            confidence=confidence,
            reason_codes=[r.value for r in reasons],
            guidance=guidance,
            product=product_info,
            batch=batch_info,
            signal_snapshot=signal_snapshot,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
