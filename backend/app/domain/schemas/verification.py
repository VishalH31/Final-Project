from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel
from app.domain.schemas.product import ProductResponse
from app.domain.schemas.batch import BatchResponse


class VerdictEnum(str, Enum):
    GENUINE = "genuine"
    SUSPICIOUS = "suspicious"
    CANNOT_VERIFY = "cannot_verify"


class ReasonCodeEnum(str, Enum):
    VERIFIED_GENUINE = "VERIFIED_GENUINE"
    REGISTRY_NOT_FOUND = "REGISTRY_NOT_FOUND"
    BATCH_EXPIRED = "BATCH_EXPIRED"
    BATCH_REVOKED = "BATCH_REVOKED"
    LABEL_LAYOUT_MISMATCH = "LABEL_LAYOUT_MISMATCH"
    OCR_PRODUCT_NAME_MISMATCH = "OCR_PRODUCT_NAME_MISMATCH"
    IMAGE_TOO_BLURRY = "IMAGE_TOO_BLURRY"
    CODE_SIGNATURE_INVALID = "CODE_SIGNATURE_INVALID"
    INSUFFICIENT_SIGNALS = "INSUFFICIENT_SIGNALS"


class SignalSnapshot(BaseModel):
    timestamp: str
    rule_executed: str
    registry_status: str
    code_integrity: str
    label_match_score: float
    ocr_consistency: str
    image_quality: str
    thresholds_used: Dict[str, float]


class ProductInfo(BaseModel):
    id: str
    display_name: str
    manufacturer_name: str


class BatchInfo(BaseModel):
    batch_number: str
    expiry_date: str
    status: str


class VerificationResponse(BaseModel):
    verification_id: str
    verdict: VerdictEnum
    confidence: float
    reason_codes: List[str]
    guidance: str
    product: Optional[ProductInfo] = None
    batch: Optional[BatchInfo] = None
    signal_snapshot: Dict[str, Any]
    created_at: str

    class Config:
        from_attributes = True
