# Decision Engine Rules & Signal Fusion Policy (Phase 1)

This document specifies the exact rules, thresholds, taxonomy, reason codes, and confidence scoring implemented by the Phase 1 **Decision Engine** inside the backend service (`backend/app/domain/decision/engine.py`).

---

## 1. Overview

The Decision Engine fuses signals from two parallel paths:
1. **Product Registry Path**: Validates batch existence, status (active/revoked/expired), and manufacturer registration.
2. **Computer Vision (CV) Path**: Analyzes label photos for layout similarity, OCR text consistency, and image quality.

The goal is to produce a single, unambiguous verdict for farmers (**genuine**, **suspicious**, or **cannot_verify**) with human-readable reason codes and actionable guidance.

**Core Principle:** False Genuine is costlier than False Suspicious. When signals conflict or image quality is insufficient, the system conservatively returns `cannot_verify` or `suspicious`.

---

## 2. Input Signals

| Signal Parameter | Data Type | Possible Values / Ranges | Description |
|------------------|-----------|--------------------------|-------------|
| `registry_status` | string | `registered`, `unknown`, `revoked`, `expired` | Batch lookup result in authoritative registry |
| `code_integrity` | string | `valid_signature`, `invalid`, `unsigned` | QR/barcode digital signature or structure check |
| `label_match_score` | float | `0.0` to `1.0` | Embedding similarity score vs reference label |
| `ocr_consistency` | string | `match`, `mismatch`, `unreadable` | OCR product name vs registry product name |
| `image_quality` | string | `pass`, `fail` | Blur/glare quality gate evaluation |

---

## 3. Decision Matrix & Rules

### 3.1 Thresholds (Configurable via Environment)

- `T_HIGH` (Default: `0.75`): High confidence threshold for label embedding match.
- `T_LOW` (Default: `0.45`): Minimum threshold below which a label is considered suspicious.

### 3.2 Rule Set

```text
RULE 1 [REVOKED_OR_TAMPERED]:
IF registry_status == 'revoked' OR code_integrity == 'invalid'
  THEN Verdict = 'suspicious'
  Reason = BATCH_REVOKED or CODE_SIGNATURE_INVALID
  Confidence = 0.95

RULE 2 [EXPIRED_BATCH]:
IF registry_status == 'expired'
  THEN Verdict = 'suspicious'
  Reason = BATCH_EXPIRED
  Confidence = 0.90

RULE 3 [CONFIRMED_GENUINE]:
IF registry_status == 'registered' AND image_quality == 'pass' AND label_match_score >= T_HIGH AND ocr_consistency != 'mismatch'
  THEN Verdict = 'genuine'
  Reason = VERIFIED_GENUINE
  Confidence = 0.85 + (label_match_score * 0.15)

RULE 4 [UNREGISTERED_CODE]:
IF registry_status == 'unknown' AND label_match_score >= T_HIGH
  THEN Verdict = 'suspicious'
  Reason = REGISTRY_NOT_FOUND
  Confidence = 0.85

RULE 5 [LABEL_MISMATCH]:
IF registry_status == 'registered' AND label_match_score < T_LOW
  THEN Verdict = 'suspicious'
  Reason = LABEL_LAYOUT_MISMATCH
  Confidence = 0.85

RULE 6 [OCR_MISMATCH]:
IF registry_status == 'registered' AND ocr_consistency == 'mismatch'
  THEN Verdict = 'suspicious'
  Reason = OCR_PRODUCT_NAME_MISMATCH
  Confidence = 0.80

RULE 7 [IMAGE_QUALITY_FAIL]:
IF image_quality == 'fail'
  THEN Verdict = 'cannot_verify'
  Reason = IMAGE_TOO_BLURRY
  Confidence = 0.50

RULE 8 [FALLBACK_CANNOT_VERIFY]:
OTHERWISE
  THEN Verdict = 'cannot_verify'
  Reason = INSUFFICIENT_SIGNALS
  Confidence = 0.50
```

---

## 4. Reason Codes Mapping

| Reason Code | Farmer-facing Copy (English) | Farmer-facing Copy (Hindi) | Action Guidance |
|-------------|------------------------------|----------------------------|-----------------|
| `VERIFIED_GENUINE` | Product batch and label match official manufacturer records. | उत्पाद बैच और लेबल आधिकारिक निर्माता रिकॉर्ड से मेल खाते हैं। | Safe to purchase and apply according to package instructions. |
| `REGISTRY_NOT_FOUND` | Scanned code is not present in the authentic product registry. | स्कैन किया गया कोड प्रामाणिक उत्पाद रजिस्ट्री में मौजूद नहीं है। | Do not buy or use this bottle. Report to your local extension worker. |
| `BATCH_EXPIRED` | This product batch has passed its expiry date. | यह उत्पाद बैच अपनी समाप्ति तिथि पार कर चुका है। | Do not apply expired chemicals. Return to retailer. |
| `BATCH_REVOKED` | This batch was recalled or revoked by the manufacturer. | यह बैच निर्माता द्वारा वापस ले लिया गया है या रद्द कर दिया गया है। | Do not use. Return product to dealer immediately. |
| `LABEL_LAYOUT_MISMATCH` | Label photo does not match the official manufacturer packaging design. | लेबल फोटो आधिकारिक निर्माता पैकेजिंग डिज़ाइन से मेल नहीं खाती है। | Package may be counterfeit. Double-check with seller. |
| `OCR_PRODUCT_NAME_MISMATCH` | Text on the label photo contradicts the registered product details. | लेबल पर छपा नाम पंजीकृत विवरण से भिन्न है। | High risk of fake label. Contact support. |
| `IMAGE_TOO_BLURRY` | Label photo is blurry or dark. | लेबल फोटो धुंधली या अंधेरी है। | Hold phone steady in good light and capture photo again. |
| `INSUFFICIENT_SIGNALS` | Unable to establish authenticity from available details. | उपलब्ध विवरणों से प्रामाणिकता स्थापित करने में असमर्थ। | Try scanning code again or consult extension worker. |

---

## 5. Audit Snapshot (`signal_snapshot`)

Every evaluation returns a full JSON snapshot of input signals and execution metrics for append-only audit persistence:

```json
{
  "timestamp": "2026-09-25T10:32:00Z",
  "rule_executed": "RULE_3_CONFIRMED_GENUINE",
  "registry_status": "registered",
  "code_integrity": "valid_signature",
  "label_match_score": 0.88,
  "ocr_consistency": "match",
  "image_quality": "pass",
  "thresholds_used": {
    "t_high": 0.75,
    "t_low": 0.45
  }
}
```
