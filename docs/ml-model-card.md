# ML & Computer Vision Model Card (Phase 1 MVP)

This document specifies the architecture, inputs, quality gates, similarity scoring, and evaluation criteria for the Computer Vision (CV) microservice used in Phase 1.

---

## 1. Model Overview

- **Service Name**: `mock_cv` / `cv_service`
- **Version**: `v1.0.0-mvp`
- **Primary Function**: Label layout consistency check, image blur quality gate, and basic text/OCR consistency check.

---

## 2. Pipeline Stages

1. **Quality Gate (Blur Detection)**:
   - Technique: Variance of Laplacian / edge magnitude gradient.
   - Threshold: Variance < `40.0` fails quality gate.
   - Output signal: `image_quality: fail` (`IMAGE_TOO_BLURRY`).

2. **Embedding & Similarity Scoring**:
   - Compares query label image against official product reference images stored in the reference bank.
   - Feature vector embedding comparison (color histogram & normalized spatial grid similarity in MVP; PyTorch MobileNet / ONNX embedding model in production).
   - Score range: `0.0` (complete mismatch) to `1.0` (exact layout match).

3. **OCR Consistency Check**:
   - Performs text region processing to extract product name keywords and regulatory registration numbers.
   - Compares extracted tokens against expected product metadata.
   - Output values: `match`, `mismatch`, or `unreadable`.

---

## 3. Output DTO Specification

Endpoint: `POST http://localhost:8001/analyze`

```json
{
  "label_match_score": 0.88,
  "ocr_consistency": "match",
  "image_quality": "pass",
  "model_version": "v1.0.0-mvp",
  "extracted_text": "KisanGuard Chlorpyrifos 50% EC REG-2026-AG-998"
}
```
