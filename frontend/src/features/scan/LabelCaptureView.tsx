import React, { useState, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import { Camera, CheckCircle2, RotateCcw, ArrowLeft } from 'lucide-react';
import { resizeImageForUpload } from '../../shared/imageUtils';

interface LabelCaptureViewProps {
  scannedCode: string;
  onBack: () => void;
  onSubmit: (imageBlob: Blob | null) => void;
}

export const LabelCaptureView: React.FC<LabelCaptureViewProps> = ({ scannedCode, onBack, onSubmit }) => {
  const { t } = useTranslation();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
    }
  };

  const handleConfirm = async () => {
    if (!selectedFile) {
      onSubmit(null);
      return;
    }

    setIsProcessing(true);
    try {
      const resizedBlob = await resizeImageForUpload(selectedFile, 1280, 0.8);
      onSubmit(resizedBlob);
    } catch (err) {
      onSubmit(selectedFile);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="card-container fade-in">
      <button onClick={onBack} className="back-btn mb-3">
        <ArrowLeft size={18} /> Back to Code Scanner
      </button>

      <div className="card-header">
        <Camera className="card-header-icon" size={24} />
        <h2>{t('capture.title')}</h2>
      </div>

      <div className="scanned-code-badge">
        <span className="badge-label">Scanned Code:</span>
        <code className="code-text">{scannedCode}</code>
      </div>

      <p className="scan-instruction">{t('capture.instruction')}</p>

      {/* Guided Overlay Container */}
      <div className="label-overlay-box">
        {previewUrl ? (
          <img src={previewUrl} alt="Captured label" className="label-preview-img" />
        ) : (
          <div className="label-guide-frame">
            <div className="guide-corner top-left"></div>
            <div className="guide-corner top-right"></div>
            <div className="guide-corner bottom-left"></div>
            <div className="guide-corner bottom-right"></div>
            <div className="guide-label-prompt">
              <Camera size={32} className="opacity-75" />
              <span>Position Bottle Label Here</span>
            </div>
          </div>
        )}
      </div>

      <input
        type="file"
        ref={fileInputRef}
        accept="image/*"
        capture="environment"
        onChange={handleFileChange}
        style={{ display: 'none' }}
      />

      <div className="action-buttons-group mt-4">
        {!previewUrl ? (
          <>
            <button
              onClick={() => fileInputRef.current?.click()}
              className="primary-btn"
            >
              <Camera size={20} /> Open Camera / Choose Photo
            </button>
            <button
              onClick={() => onSubmit(null)}
              className="secondary-btn"
            >
              Skip Photo (Scan Registry Only)
            </button>
          </>
        ) : (
          <>
            <button
              onClick={() => {
                setSelectedFile(null);
                setPreviewUrl(null);
              }}
              className="secondary-btn"
            >
              <RotateCcw size={18} /> {t('capture.retake')}
            </button>
            <button
              onClick={handleConfirm}
              disabled={isProcessing}
              className="primary-btn"
            >
              <CheckCircle2 size={20} /> {isProcessing ? 'Compressing...' : t('capture.confirm')}
            </button>
          </>
        )}
      </div>
    </div>
  );
};
