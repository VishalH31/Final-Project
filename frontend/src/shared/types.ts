export type VerdictType = 'genuine' | 'suspicious' | 'cannot_verify';

export interface ProductInfo {
  id: string;
  display_name: string;
  manufacturer_name: string;
}

export interface BatchInfo {
  batch_number: string;
  expiry_date: string;
  status: string;
}

export interface SignalSnapshot {
  timestamp: string;
  rule_executed: string;
  registry_status: string;
  code_integrity: string;
  label_match_score: number;
  ocr_consistency: string;
  image_quality: string;
  thresholds_used: {
    t_high: number;
    t_low: number;
  };
}

export interface VerificationResponse {
  verification_id: string;
  verdict: VerdictType;
  confidence: number;
  reason_codes: string[];
  guidance: string;
  product?: ProductInfo | null;
  batch?: BatchInfo | null;
  signal_snapshot: SignalSnapshot;
  created_at: string;
}

export interface SavedScanRecord {
  verification_id: string;
  scanned_payload: string;
  verdict: VerdictType;
  product_name: string;
  batch_number: string;
  created_at: string;
  guidance: string;
  reason_codes: string[];
}
