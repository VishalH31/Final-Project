from typing import Optional
from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: str
    manufacturer_id: str
    regulatory_id: str
    display_name: str
    brand_name: Optional[str] = None
    reference_image_url: Optional[str] = None

    class Config:
        from_attributes = True
