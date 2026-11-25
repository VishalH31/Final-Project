from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple
from app.core.config import settings
from app.domain.schemas.verification import ReasonCodeEnum, VerdictEnum


def evaluate_decision(
    registry_status: str,  # registered, unknown, revoked, expired
    code_integrity: str,  # valid_signature, invalid, unsigned
    label_match_score: float,  # 0.0 - 1.0
    ocr_consistency: str,  # match, mismatch, unreadable
    image_quality: str,  # pass, fail
    t_high: float = None,
    t_low: float = None,
) -> Tuple[VerdictEnum, float, List[ReasonCodeEnum], str, Dict[str, Any]]:
    """
    Decision fusion engine implementing architecture §5.3 rules matrix.

    Returns:
      - verdict (VerdictEnum): genuine, suspicious, cannot_verify
      - confidence (float): 0.0 to 1.0
      - reason_codes (List[ReasonCodeEnum])
      - guidance (str): farmer-facing guidance copy
      - signal_snapshot (dict): audit snapshot dictionary
    """
    high_threshold = t_high if t_high is not None else settings.t_high
    low_threshold = t_low if t_low is not None else settings.t_low

    rule_executed = "RULE_UNKNOWN"
    verdict = VerdictEnum.CANNOT_VERIFY
    confidence = 0.50
    reasons: List[ReasonCodeEnum] = []
    guidance = ""

    # Rule 1: Revoked Batch or Tampered Code
    if registry_status == "revoked" or code_integrity == "invalid":
        rule_executed = "RULE_1_REVOKED_OR_TAMPERED"
        verdict = VerdictEnum.SUSPICIOUS
        confidence = 0.95
        if registry_status == "revoked":
            reasons.append(ReasonCodeEnum.BATCH_REVOKED)
        if code_integrity == "invalid":
            reasons.append(ReasonCodeEnum.CODE_SIGNATURE_INVALID)
        guidance = "This product batch has been revoked by the manufacturer or the code integrity failed. Do not use. Return to dealer."

    # Rule 2: Expired Batch
    elif registry_status == "expired":
        rule_executed = "RULE_2_EXPIRED_BATCH"
        verdict = VerdictEnum.SUSPICIOUS
        confidence = 0.90
        reasons.append(ReasonCodeEnum.BATCH_EXPIRED)
        guidance = "This product batch has passed its expiry date. Do not apply expired chemicals."

    # Rule 3: Confirmed Genuine
    elif (
        registry_status == "registered"
        and image_quality == "pass"
        and label_match_score >= high_threshold
        and ocr_consistency != "mismatch"
    ):
        rule_executed = "RULE_3_CONFIRMED_GENUINE"
        verdict = VerdictEnum.GENUINE
        confidence = round(min(0.99, 0.85 + (label_match_score * 0.14)), 2)
        reasons.append(ReasonCodeEnum.VERIFIED_GENUINE)
        guidance = "Product batch and label match official manufacturer records. Safe to purchase and apply."

    # Rule 4: Unregistered Code (Registry Miss)
    elif registry_status == "unknown" and label_match_score >= high_threshold:
        rule_executed = "RULE_4_UNREGISTERED_CODE"
        verdict = VerdictEnum.SUSPICIOUS
        confidence = 0.85
        reasons.append(ReasonCodeEnum.REGISTRY_NOT_FOUND)
        guidance = "Scanned code is not present in the authentic product registry. Do not buy or use this packaging."

    # Rule 5: Label Mismatch
    elif registry_status == "registered" and label_match_score < low_threshold:
        rule_executed = "RULE_5_LABEL_MISMATCH"
        verdict = VerdictEnum.SUSPICIOUS
        confidence = 0.85
        reasons.append(ReasonCodeEnum.LABEL_LAYOUT_MISMATCH)
        guidance = "Label photo does not match official manufacturer packaging design. Package may be counterfeit."

    # Rule 6: OCR Product Name Mismatch
    elif registry_status == "registered" and ocr_consistency == "mismatch":
        rule_executed = "RULE_6_OCR_MISMATCH"
        verdict = VerdictEnum.SUSPICIOUS
        confidence = 0.80
        reasons.append(ReasonCodeEnum.OCR_PRODUCT_NAME_MISMATCH)
        guidance = "Text on the label photo contradicts registered product details. High risk of fake label."

    # Rule 7: Image Quality Gate Fail
    elif image_quality == "fail":
        rule_executed = "RULE_7_IMAGE_QUALITY_FAIL"
        verdict = VerdictEnum.CANNOT_VERIFY
        confidence = 0.50
        reasons.append(ReasonCodeEnum.IMAGE_TOO_BLURRY)
        guidance = "Label photo is blurry, dark, or unreadable. Hold phone steady in good light and capture photo again."

    # Rule 8: Unregistered Code with Low/Medium Quality Label
    elif registry_status == "unknown":
        rule_executed = "RULE_8_UNREGISTERED_GENERIC"
        verdict = VerdictEnum.SUSPICIOUS
        confidence = 0.80
        reasons.append(ReasonCodeEnum.REGISTRY_NOT_FOUND)
        guidance = "Code not found in official registry. Exercise extreme caution."

    # Rule 9: Default Fallback Cannot Verify
    else:
        rule_executed = "RULE_9_FALLBACK_CANNOT_VERIFY"
        verdict = VerdictEnum.CANNOT_VERIFY
        confidence = 0.50
        reasons.append(ReasonCodeEnum.INSUFFICIENT_SIGNALS)
        guidance = "Unable to establish product authenticity from available details. Scan again or consult extension worker."

    signal_snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "rule_executed": rule_executed,
        "registry_status": registry_status,
        "code_integrity": code_integrity,
        "label_match_score": float(label_match_score),
        "ocr_consistency": ocr_consistency,
        "image_quality": image_quality,
        "thresholds_used": {
            "t_high": high_threshold,
            "t_low": low_threshold,
        },
    }

    return verdict, confidence, reasons, guidance, signal_snapshot
