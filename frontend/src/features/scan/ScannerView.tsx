import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { QrCode, Camera, ArrowRight, ShieldAlert, Sparkles } from 'lucide-react';
import { Html5QrcodeScanner } from 'html5-qrcode';

interface ScannerViewProps {
  onCodeScanned: (code: string) => void;
}

export const ScannerView: React.FC<ScannerViewProps> = ({ onCodeScanned }) => {
  const { t } = useTranslation();
  const [manualCode, setManualCode] = useState('');
  const [scanMode, setScanMode] = useState<'camera' | 'manual'>('camera');
  const [cameraError, setCameraError] = useState(false);

  useEffect(() => {
    let scanner: Html5QrcodeScanner | null = null;
    if (scanMode === 'camera') {
      try {
        scanner = new Html5QrcodeScanner(
          'qr-reader',
          { fps: 10, qrbox: { width: 250, height: 250 } },
          /* verbose= */ false
        );
        scanner.render(
          (decodedText) => {
            if (scanner) {
              scanner.clear().catch(() => {});
            }
            onCodeScanned(decodedText);
          },
          (_error) => {
            // ignore frame errors
          }
        );
      } catch (err) {
        setCameraError(true);
      }
    }

    return () => {
      if (scanner) {
        scanner.clear().catch(() => {});
      }
    };
  }, [scanMode, onCodeScanned]);

  const handleManualSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (manualCode.trim()) {
      onCodeScanned(manualCode.trim());
    }
  };

  const setPresetCode = (preset: string) => {
    setManualCode(preset);
    onCodeScanned(preset);
  };

  return (
    <div className="card-container fade-in">
      <div className="card-header">
        <QrCode className="card-header-icon" size={24} />
        <h2>{t('scanner.title')}</h2>
      </div>

      <div className="mode-toggle">
        <button
          className={`toggle-btn ${scanMode === 'camera' ? 'active' : ''}`}
          onClick={() => setScanMode('camera')}
        >
          <Camera size={18} /> Camera Scan
        </button>
        <button
          className={`toggle-btn ${scanMode === 'manual' ? 'active' : ''}`}
          onClick={() => setScanMode('manual')}
        >
          <QrCode size={18} /> Manual Code Entry
        </button>
      </div>

      {scanMode === 'camera' ? (
        <div className="scanner-camera-box">
          <p className="scan-instruction">{t('scanner.instruction')}</p>
          <div id="qr-reader" className="qr-reader-viewport"></div>
          {cameraError && (
            <div className="alert alert-warning">
              <ShieldAlert size={18} />
              <span>Camera unavailable or permissions denied. Use manual entry or file upload below.</span>
            </div>
          )}
        </div>
      ) : (
        <form onSubmit={handleManualSubmit} className="manual-form">
          <label className="input-label">{t('scanner.manualLabel')}</label>
          <input
            type="text"
            className="text-input"
            placeholder={t('scanner.manualPlaceholder')}
            value={manualCode}
            onChange={(e) => setManualCode(e.target.value)}
            required
          />
          <button type="submit" className="primary-btn mt-4">
            Proceed to Label Photo <ArrowRight size={18} />
          </button>
        </form>
      )}

      {/* Preset Demo Codes Section */}
      <div className="demo-presets-box">
        <div className="demo-presets-title">
          <Sparkles size={16} /> Demo Seed Codes (Tap to Test):
        </div>
        <div className="preset-buttons">
          <button
            className="preset-chip chip-genuine"
            onClick={() => setPresetCode('CPD:mfg-001:prod-100:B2026-001')}
          >
            ✓ Authentic Batch (Chlorpyrifos)
          </button>
          <button
            className="preset-chip chip-expired"
            onClick={() => setPresetCode('CPD:mfg-001:prod-300:B2024-EXP')}
          >
            ⚠ Expired Batch (Mancozeb)
          </button>
          <button
            className="preset-chip chip-revoked"
            onClick={() => setPresetCode('CPD:mfg-001:prod-100:B2026-REVOKED')}
          >
            ❌ Revoked Batch
          </button>
          <button
            className="preset-chip chip-unknown"
            onClick={() => setPresetCode('CPD:mfg-999:prod-999:UNKNOWN-999')}
          >
            ❓ Code Not In Registry
          </button>
        </div>
      </div>
    </div>
  );
};
