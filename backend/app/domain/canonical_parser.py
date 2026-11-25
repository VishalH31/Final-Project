import hashlib
import json
import re
from urllib.parse import parse_qs, urlparse


def compute_payload_hash(payload: str) -> str:
    cleaned = payload.strip()
    return hashlib.sha256(cleaned.encode("utf-8")).hexdigest()


def parse_canonical_payload(raw_payload: str) -> dict:
    """
    Parses QR or barcode raw string into normalized fields:
    - manufacturer_id
    - product_id
    - batch_number
    - code_integrity ('valid_signature', 'unsigned', 'invalid')
    - hash
    """
    cleaned = raw_payload.strip()
    payload_hash = compute_payload_hash(cleaned)

    result = {
        "raw_payload": cleaned,
        "payload_hash": payload_hash,
        "manufacturer_id": None,
        "product_id": None,
        "batch_number": None,
        "code_integrity": "unsigned",
    }

    if not cleaned:
        result["code_integrity"] = "invalid"
        return result

    # Format 1: CPD structured delimited string (e.g., CPD:MFG01:PROD100:B2026-001)
    if cleaned.startswith("CPD:"):
        parts = cleaned.split(":")
        if len(parts) >= 4:
            result["manufacturer_id"] = parts[1]
            result["product_id"] = parts[2]
            result["batch_number"] = parts[3]
            result["code_integrity"] = "valid_signature"
            return result

    # Format 2: JSON payload string
    if cleaned.startswith("{") and cleaned.endswith("}"):
        try:
            data = json.loads(cleaned)
            result["manufacturer_id"] = data.get("mfg") or data.get("manufacturer_id")
            result["product_id"] = data.get("prod") or data.get("product_id")
            result["batch_number"] = data.get("batch") or data.get("batch_number")
            result["code_integrity"] = "valid_signature"
            return result
        except json.JSONDecodeError:
            pass

    # Format 3: URL format (e.g. https://verify.agri.org/scan?mfg=MFG01&prod=PROD100&batch=B2026-001)
    if "http://" in cleaned or "https://" in cleaned:
        try:
            parsed_url = urlparse(cleaned)
            query_params = parse_qs(parsed_url.query)
            if "batch" in query_params:
                result["batch_number"] = query_params["batch"][0]
                result["manufacturer_id"] = query_params.get("mfg", [None])[0]
                result["product_id"] = query_params.get("prod", [None])[0]
                result["code_integrity"] = "valid_signature"
                return result
        except Exception:
            pass

    # Format 4: Fallback batch number extraction using regex pattern (e.g. B2026-001 or BATCH-123)
    match = re.search(r"(B202[0-9]-[0-9]+|BATCH-[A-Z0-9]+)", cleaned, re.IGNORECASE)
    if match:
        result["batch_number"] = match.group(1).upper()
        result["code_integrity"] = "unsigned"
    else:
        result["batch_number"] = cleaned.upper()
        result["code_integrity"] = "unsigned"

    return result
