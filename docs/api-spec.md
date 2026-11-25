# API Specification (Phase 1)

This document provides complete documentation for the Counterfeit Pesticide Detection REST API endpoints.

Base URL: `http://localhost:8000/v1`

---

## Endpoints Summary

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/health` | Server health & liveness status | None |
| `POST` | `/v1/verifications` | Submit code payload & label photo for verification | None (Rate Limited) |
| `GET` | `/v1/verifications/{id}` | Retrieve past verification record | None |
| `GET` | `/v1/products/{id}` | Retrieve product details & reference images | None |
| `GET` | `/v1/products` | List registered products | None |
| `POST` | `/v1/ingest/batches` | Register or update batch records | `X-API-Key` |

---

## Detailed Specifications

### 1. `GET /health`
Returns backend API operational status.

**Response `200 OK`**:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "service": "counterfeit-pesticide-detection-api"
}
```

---

### 2. `POST /v1/verifications`
Submits a scanned QR/barcode string alongside an uploaded label image file for authenticity verification.

**Request (`multipart/form-data`)**:
- `scanned_payload` (string, required): Scanned QR or barcode content (e.g., `CPD:MFG01:PROD100:B2026-001`).
- `device_hash` (string, optional): Anonymous device fingerprint for rate limiting.
- `image` (file, optional): Uploaded JPEG/PNG label photo.

**Response `200 OK`**:
```json
{
  "verification_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "verdict": "genuine",
  "confidence": 0.92,
  "reason_codes": ["VERIFIED_GENUINE"],
  "guidance": "Product batch and label match official manufacturer records. Safe to purchase.",
  "product": {
    "id": "prod-100",
    "display_name": "KisanGuard Chlorpyrifos 50% EC",
    "manufacturer_name": "AgriCrop India Ltd"
  },
  "batch": {
    "batch_number": "B2026-001",
    "expiry_date": "2027-12-31",
    "status": "active"
  },
  "signal_snapshot": {
    "registry_status": "registered",
    "code_integrity": "valid_signature",
    "label_match_score": 0.88,
    "ocr_consistency": "match",
    "image_quality": "pass"
  },
  "created_at": "2026-09-25T10:32:00Z"
}
```

---

### 3. `GET /v1/verifications/{id}`
Retrieves details of a previous verification by UUID.

**Response `200 OK`**: Same schema as `POST /v1/verifications`.

**Response `404 Not Found`**:
```json
{
  "detail": "Verification record not found"
}
```

---

### 4. `POST /v1/ingest/batches`
Allows manufacturers to register new batch records and update reference image metadata.

**Headers**:
- `X-API-Key` (string, required): Manufacturer API key (e.g. `mfg_key_kisanguard_123`).

**Request Body (`application/json`)**:
```json
{
  "manufacturer_id": "mfg-001",
  "product_id": "prod-100",
  "batch_number": "B2026-005",
  "registration_number": "REG-2026-AG-998",
  "mfg_date": "2026-01-01",
  "expiry_date": "2028-01-01",
  "qr_payload": "CPD:MFG01:PROD100:B2026-005",
  "reference_image_url": "https://storage.agricrop.com/ref/prod-100.jpg"
}
```

**Response `201 Created`**:
```json
{
  "batch_id": "batch-8849-xyz",
  "status": "active",
  "message": "Batch registered successfully"
}
```

---

### 5. `GET /v1/products`
Lists registered products in the registry.

**Response `200 OK`**:
```json
[
  {
    "id": "prod-100",
    "manufacturer_id": "mfg-001",
    "regulatory_id": "REG-2026-AG-998",
    "display_name": "KisanGuard Chlorpyrifos 50% EC",
    "brand_name": "KisanGuard",
    "reference_image_url": "https://example.com/ref/kisanguard.jpg"
  }
]
```
