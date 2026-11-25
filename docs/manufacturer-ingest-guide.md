# Manufacturer Ingest Integration Guide (Phase 1)

This guide walks pesticide manufacturers and authorized distributors through integrating their batch metadata and QR payload serialization data with the Counterfeit Pesticide Detection Platform.

---

## 1. Authentication

All manufacturer ingestion endpoints require an API Key provided during manufacturer onboarding. Pass your API Key in the HTTP Request Header:

```http
X-API-Key: mfg_key_kisanguard_123
```

---

## 2. Registering Batches

### Endpoint
`POST /v1/ingest/batches`

### Request Example (cURL)
```bash
curl -X POST "http://localhost:8000/v1/ingest/batches" \
  -H "X-API-Key: mfg_key_kisanguard_123" \
  -H "Content-Type: application/json" \
  -d '{
    "manufacturer_id": "mfg-001",
    "product_id": "prod-100",
    "batch_number": "B2026-010",
    "registration_number": "CIB-REG-9912",
    "mfg_date": "2026-03-01",
    "expiry_date": "2028-03-01",
    "qr_payload": "CPD:MFG01:PROD100:B2026-010",
    "reference_image_url": "http://localhost:8000/static/references/kisanguard.jpg"
  }'
```

---

## 3. QR Payload Format Standard

To ensure instant resolution during field scans, QR codes printed on pesticide packaging should conform to one of the following standard formats:

1. **Structured Delimited Standard (Recommended)**:
   `CPD:<MANUFACTURER_ID>:<PRODUCT_ID>:<BATCH_NUMBER>`
   *Example:* `CPD:MFG01:PROD100:B2026-010`

2. **JSON Object Format**:
   `{"mfg": "MFG01", "prod": "PROD100", "batch": "B2026-010"}`

3. **URL Query Format**:
   `https://verify.agri.org/scan?mfg=MFG01&prod=PROD100&batch=B2026-010`
