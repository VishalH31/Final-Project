import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import './i18n';
import { Header } from './components/Header';
import { Navigation, TabType } from './components/Navigation';
import { ScannerView } from './features/scan/ScannerView';
import { LabelCaptureView } from './features/scan/LabelCaptureView';
import { ProcessingView } from './features/verification/ProcessingView';
import { ResultView } from './features/verification/ResultView';
import { HistoryView } from './features/history/HistoryView';
import { EducationView } from './features/education/EducationView';
import { submitVerification } from './shared/api';
import { SavedScanRecord, VerificationResponse } from './shared/types';
import { QrCode, ShieldCheck, Zap, Sparkles } from 'lucide-react';

export const App: React.FC = () => {
  const { i18n, t } = useTranslation();
  const [activeTab, setActiveTab] = useState<TabType>('home');
  const [scanStep, setScanStep] = useState<'scan' | 'capture' | 'processing' | 'result'>('scan');

  const [scannedCode, setScannedCode] = useState<string>('');
  const [verificationResult, setVerificationResult] = useState<VerificationResponse | null>(null);
  const [historyRecords, setHistoryRecords] = useState<SavedScanRecord[]>([]);

  // Load history from localStorage
  useEffect(() => {
    const saved = localStorage.getItem('cpd_scan_history');
    if (saved) {
      try {
        setHistoryRecords(JSON.parse(saved));
      } catch (e) {}
    }
  }, []);

  const handleLanguageToggle = () => {
    const nextLang = i18n.language === 'en' ? 'hi' : 'en';
    i18n.changeLanguage(nextLang);
  };

  const handleCodeScanned = (code: string) => {
    setScannedCode(code);
    setScanStep('capture');
  };

  const handleLabelSubmit = async (imageBlob: Blob | null) => {
    setScanStep('processing');
    try {
      const res = await submitVerification(scannedCode, imageBlob, 'device-fingerprint-demo');
      setVerificationResult(res);

      // Save record to local scan history
      const newRecord: SavedScanRecord = {
        verification_id: res.verification_id,
        scanned_payload: scannedCode,
        verdict: res.verdict,
        product_name: res.product?.display_name || scannedCode,
        batch_number: res.batch?.batch_number || 'N/A',
        created_at: new Date().toISOString(),
        guidance: res.guidance,
        reason_codes: res.reason_codes,
      };

      const updatedHistory = [newRecord, ...historyRecords.slice(0, 20)];
      setHistoryRecords(updatedHistory);
      localStorage.setItem('cpd_scan_history', JSON.stringify(updatedHistory));

      setScanStep('result');
    } catch (err: any) {
      // Fallback mock response for standalone demo mode if backend server is unreachable
      const fallbackResult: VerificationResponse = {
        verification_id: 'demo-fallback-uuid-100',
        verdict: 'suspicious',
        confidence: 0.85,
        reason_codes: ['REGISTRY_NOT_FOUND'],
        guidance: 'Backend service unreachable. Treat unverified batch with caution.',
        signal_snapshot: {
          timestamp: new Date().toISOString(),
          rule_executed: 'RULE_OFFLINE_DEMO',
          registry_status: 'unknown',
          code_integrity: 'unsigned',
          label_match_score: 0.35,
          ocr_consistency: 'unreadable',
          image_quality: 'pass',
          thresholds_used: { t_high: 0.75, t_low: 0.45 },
        },
        created_at: new Date().toISOString(),
      };
      setVerificationResult(fallbackResult);
      setScanStep('result');
    }
  };

  const resetScanFlow = () => {
    setScannedCode('');
    setVerificationResult(null);
    setScanStep('scan');
  };

  const handleSelectHistoryRecord = (record: SavedScanRecord) => {
    const recordAsResult: VerificationResponse = {
      verification_id: record.verification_id,
      verdict: record.verdict,
      confidence: 0.90,
      reason_codes: record.reason_codes,
      guidance: record.guidance,
      product: {
        id: 'hist-id',
        display_name: record.product_name,
        manufacturer_name: 'Verified Manufacturer',
      },
      batch: {
        batch_number: record.batch_number,
        expiry_date: '2027-12-31',
        status: 'active',
      },
      signal_snapshot: {
        timestamp: record.created_at,
        rule_executed: 'HISTORICAL_VIEW',
        registry_status: 'registered',
        code_integrity: 'valid_signature',
        label_match_score: 0.88,
        ocr_consistency: 'match',
        image_quality: 'pass',
        thresholds_used: { t_high: 0.75, t_low: 0.45 },
      },
      created_at: record.created_at,
    };
    setVerificationResult(recordAsResult);
    setActiveTab('scan');
    setScanStep('result');
  };

  return (
    <div className="app-container">
      <Header currentLang={i18n.language} onLanguageToggle={handleLanguageToggle} />

      <main className="main-content">
        {activeTab === 'home' && (
          <div className="fade-in">
            <div className="home-hero-card">
              <h2 className="hero-title">Protect Your Crops with Authentic Pesticides</h2>
              <p className="hero-desc">
                Instant QR/barcode scan & AI label verification for farmers and extension workers.
              </p>
              <button
                onClick={() => {
                  setActiveTab('scan');
                  resetScanFlow();
                }}
                className="hero-scan-btn"
              >
                <QrCode size={24} /> {t('actions.scanNow')}
              </button>
            </div>

            <div className="quick-stats-grid">
              <div className="stat-card">
                <div className="stat-icon">
                  <ShieldCheck size={24} />
                </div>
                <div>
                  <div className="stat-number">3-Signal</div>
                  <div className="stat-label">Registry + CV Fusion</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon">
                  <Zap size={24} />
                </div>
                <div>
                  <div className="stat-number">&lt; 3 Sec</div>
                  <div className="stat-label">Instant Verification</div>
                </div>
              </div>
            </div>

            <div className="card-container">
              <div className="card-header">
                <Sparkles className="card-header-icon" size={20} />
                <h3>How It Works</h3>
              </div>
              <ol className="reasons-list">
                <li className="reason-item">
                  <span className="reason-dot"></span>
                  <strong>1. Scan Code:</strong> Point camera at pesticide bottle QR or barcode.
                </li>
                <li className="reason-item">
                  <span className="reason-dot"></span>
                  <strong>2. Photo Capture:</strong> Snap a clear photo of the bottle front label.
                </li>
                <li className="reason-item">
                  <span className="reason-dot"></span>
                  <strong>3. Get Verdict:</strong> Instant <em>Genuine</em>, <em>Suspicious</em>, or <em>Cannot Verify</em> answer.
                </li>
              </ol>
            </div>
          </div>
        )}

        {activeTab === 'scan' && (
          <>
            {scanStep === 'scan' && <ScannerView onCodeScanned={handleCodeScanned} />}
            {scanStep === 'capture' && (
              <LabelCaptureView
                scannedCode={scannedCode}
                onBack={() => setScanStep('scan')}
                onSubmit={handleLabelSubmit}
              />
            )}
            {scanStep === 'processing' && <ProcessingView />}
            {scanStep === 'result' && verificationResult && (
              <ResultView result={verificationResult} onScanAnother={resetScanFlow} />
            )}
          </>
        )}

        {activeTab === 'history' && (
          <HistoryView
            records={historyRecords}
            onClearHistory={() => {
              setHistoryRecords([]);
              localStorage.removeItem('cpd_scan_history');
            }}
            onSelectRecord={handleSelectHistoryRecord}
          />
        )}

        {activeTab === 'guide' && <EducationView />}
      </main>

      <Navigation activeTab={activeTab} onTabChange={(tab) => {
        setActiveTab(tab);
        if (tab === 'scan' && scanStep === 'result') {
          // Keep current result or reset
        }
      }} />
    </div>
  );
};

export default App;
