from app.domain.decision.engine import evaluate_decision
from app.domain.schemas.verification import ReasonCodeEnum, VerdictEnum


def test_rule_3_confirmed_genuine():
    verdict, confidence, reasons, guidance, snapshot = evaluate_decision(
        registry_status="registered",
        code_integrity="valid_signature",
        label_match_score=0.88,
        ocr_consistency="match",
        image_quality="pass",
    )
    assert verdict == VerdictEnum.GENUINE
    assert confidence > 0.85
    assert ReasonCodeEnum.VERIFIED_GENUINE in reasons


def test_rule_4_unregistered_code_suspicious():
    verdict, confidence, reasons, guidance, snapshot = evaluate_decision(
        registry_status="unknown",
        code_integrity="unsigned",
        label_match_score=0.85,
        ocr_consistency="match",
        image_quality="pass",
    )
    assert verdict == VerdictEnum.SUSPICIOUS
    assert ReasonCodeEnum.REGISTRY_NOT_FOUND in reasons


def test_rule_5_label_mismatch_suspicious():
    verdict, confidence, reasons, guidance, snapshot = evaluate_decision(
        registry_status="registered",
        code_integrity="valid_signature",
        label_match_score=0.30,  # Below T_low (0.45)
        ocr_consistency="match",
        image_quality="pass",
    )
    assert verdict == VerdictEnum.SUSPICIOUS
    assert ReasonCodeEnum.LABEL_LAYOUT_MISMATCH in reasons


def test_rule_1_revoked_batch_suspicious():
    verdict, confidence, reasons, guidance, snapshot = evaluate_decision(
        registry_status="revoked",
        code_integrity="valid_signature",
        label_match_score=0.90,
        ocr_consistency="match",
        image_quality="pass",
    )
    assert verdict == VerdictEnum.SUSPICIOUS
    assert ReasonCodeEnum.BATCH_REVOKED in reasons


def test_rule_2_expired_batch_suspicious():
    verdict, confidence, reasons, guidance, snapshot = evaluate_decision(
        registry_status="expired",
        code_integrity="valid_signature",
        label_match_score=0.90,
        ocr_consistency="match",
        image_quality="pass",
    )
    assert verdict == VerdictEnum.SUSPICIOUS
    assert ReasonCodeEnum.BATCH_EXPIRED in reasons


def test_rule_7_image_quality_fail_cannot_verify():
    verdict, confidence, reasons, guidance, snapshot = evaluate_decision(
        registry_status="registered",
        code_integrity="valid_signature",
        label_match_score=0.88,
        ocr_consistency="match",
        image_quality="fail",
    )
    assert verdict == VerdictEnum.CANNOT_VERIFY
    assert ReasonCodeEnum.IMAGE_TOO_BLURRY in reasons
