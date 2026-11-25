import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  PhoneCall,
  RotateCcw,
  ChevronDown,
  ChevronUp,
  ShieldAlert,
  PackageCheck,
  Calendar,
  Building2,
} from 'lucide-react';
import { VerificationResponse } from '../../shared/types';

interface ResultViewProps {
  result: VerificationResponse;
  onScanAnother: () => void;
}

export const ResultView: React.FC<ResultViewProps> = ({ result, onScanAnother }) => {
  const { t } = useTranslation();
  const [showDetails, setShowDetails] = useState(false);

  const getVerdictTheme = () => {
    switch (result.verdict) {
      case 'genuine':
        return {
          badgeClass: 'badge-genuine',
          icon: CheckCircle2,
          title: t('verdict.genuine'),
          subtitle: t('verdictSubtitle.genuine'),
        };
      case 'suspicious':
        return {
          badgeClass: 'badge-suspicious',
          icon: AlertTriangle,
          title: t('verdict.suspicious'),
          subtitle: t('verdictSubtitle.suspicious'),
        };
      case 'cannot_verify':
      default:
        return {
          badgeClass: 'badge-cannot-verify',
          icon: HelpCircle,
          title: t('verdict.cannot_verify'),
          subtitle: t('verdictSubtitle.cannot_verify'),
        };
    }
  };

  const theme = getVerdictTheme();
  const Icon = theme.icon;

  return (
    <div className="card-container fade-in result-card">
      {/* Top Banner */}
      <div className={`verdict-banner ${theme.badgeClass}`}>
        <div className="verdict-icon-box">
          <Icon size={44} />
        </div>
        <h2 className="verdict-title">{theme.title}</h2>
        <p className="verdict-subtitle">{theme.subtitle}</p>

        <div className="confidence-pill">
          Confidence: {Math.round(result.confidence * 100)}%
        </div>
      </div>

      {/* Guidance Alert Banner */}
      <div className={`guidance-alert alert-${result.verdict}`}>
        <ShieldAlert size={20} className="flex-shrink-0" />
        <p className="guidance-text">{result.guidance}</p>
      </div>

      {/* Product & Batch Card */}
      {result.product && (
        <div className="product-details-card">
          <h3 className="card-section-title">
            <PackageCheck size={18} /> Verified Product Record
          </h3>
          <div className="product-info-grid">
            <div className="info-item">
              <span className="info-label">Product Name</span>
              <strong className="info-value">{result.product.display_name}</strong>
            </div>
            <div className="info-item">
              <span className="info-label">Manufacturer</span>
              <span className="info-value flex-align">
                <Building2 size={14} /> {result.product.manufacturer_name}
              </span>
            </div>
            {result.batch && (
              <>
                <div className="info-item">
                  <span className="info-label">Batch Number</span>
                  <strong className="info-value">{result.batch.batch_number}</strong>
                </div>
                <div className="info-item">
                  <span className="info-label">Expiry Date</span>
                  <span className="info-value flex-align">
                    <Calendar size={14} /> {result.batch.expiry_date}
                  </span>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {/* Reason Codes Section */}
      <div className="reasons-box">
        <h4 className="reasons-heading">Detection Signals & Reason Codes:</h4>
        <ul className="reasons-list">
          {result.reason_codes.map((code, idx) => (
            <li key={idx} className="reason-item">
              <span className="reason-dot"></span>
              <span>{t(`reasons.${code}`, code)}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Expandable Technical Details */}
      <div className="technical-details-toggle mt-3">
        <button
          onClick={() => setShowDetails(!showDetails)}
          className="details-toggle-btn"
        >
          <span>Audit Signal Snapshot</span>
          {showDetails ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
        </button>

        {showDetails && (
          <div className="technical-details-content fade-in">
            <div className="snapshot-grid">
              <div className="snap-row">
                <span>Rule Executed:</span>
                <code>{result.signal_snapshot.rule_executed}</code>
              </div>
              <div className="snap-row">
                <span>Registry Status:</span>
                <strong>{result.signal_snapshot.registry_status}</strong>
              </div>
              <div className="snap-row">
                <span>Code Integrity:</span>
                <strong>{result.signal_snapshot.code_integrity}</strong>
              </div>
              <div className="snap-row">
                <span>Label Match Score:</span>
                <strong>{Math.round(result.signal_snapshot.label_match_score * 100)}%</strong>
              </div>
              <div className="snap-row">
                <span>OCR Consistency:</span>
                <strong>{result.signal_snapshot.ocr_consistency}</strong>
              </div>
              <div className="snap-row">
                <span>Image Quality Gate:</span>
                <strong>{result.signal_snapshot.image_quality}</strong>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Bottom Actions */}
      <div className="result-actions mt-4">
        <button onClick={onScanAnother} className="primary-btn">
          <RotateCcw size={18} /> {t('actions.scanAnother')}
        </button>
        <a
          href="tel:18001801551"
          className="secondary-btn call-btn"
        >
          <PhoneCall size={18} /> Kisan Helpline (1800-180-1551)
        </a>
      </div>
    </div>
  );
};
