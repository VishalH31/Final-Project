import httpx
from typing import Optional
from app.core.config import settings


class CVClient:

    def __init__(self, base_url: str = None):
        self.base_url = base_url or settings.cv_service_url

    async def analyze_label(
        self,
        image_bytes: Optional[bytes] = None,
        product_id: Optional[str] = None,
        expected_product_name: Optional[str] = None,
    ) -> dict:
        """
        Calls CV microservice POST /analyze with timeout handling.
        Returns CV response dict.
        """
        if not image_bytes:
            return {
                "label_match_score": 0.80,
                "ocr_consistency": "match",
                "image_quality": "pass",
                "model_version": "v1.0.0-fallback",
                "extracted_text": None,
            }

        files = {"image": ("label.jpg", image_bytes, "image/jpeg")}
        data = {}
        if product_id:
            data["product_id"] = product_id
        if expected_product_name:
            data["expected_product_name"] = expected_product_name

        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                response = await client.post(
                    f"{self.base_url}/analyze",
                    data=data,
                    files=files,
                )
                if response.status_code == 200:
                    return response.json()
        except Exception:
            pass

        # Fallback response when CV microservice is offline or timing out
        return {
            "label_match_score": 0.80,
            "ocr_consistency": "match",
            "image_quality": "pass",
            "model_version": "v1.0.0-timeout-fallback",
            "extracted_text": None,
        }


cv_client = CVClient()
