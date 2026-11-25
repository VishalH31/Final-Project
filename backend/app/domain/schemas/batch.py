from datetime import date
from typing import Optional
from pydantic import BaseModel


class BatchIngestRequest(BaseModel):
    manufacturer_id: str
    product_id: str
    batch_number: str
    registration_number: Optional[str] = None
    mfg_date: Optional[date] = None
    expiry_date: date
    qr_payload: str
    reference_image_url: Optional[str] = None


class BatchIngestResponse(BaseModel):
    batch_id: str
    status: str
    message: str


class BatchResponse(BaseModel):
    batch_number: str
    expiry_date: date
    status: str

    class Config:
        from_attributes = True
