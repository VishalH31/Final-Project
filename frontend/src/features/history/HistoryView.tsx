import React from 'react';
import { History, CheckCircle2, AlertTriangle, HelpCircle, Trash2 } from 'lucide-react';
import { SavedScanRecord } from '../../shared/types';

interface HistoryViewProps {
  records: SavedScanRecord[];
  onClearHistory: () => void;
  onSelectRecord: (record: SavedScanRecord) => void;
}

export const HistoryView: React.FC<HistoryViewProps> = ({
  records,
  onClearHistory,
  onSelectRecord,
}) => {
  const getVerdictIcon = (verdict: string) => {
    switch (verdict) {
      case 'genuine':
        return <CheckCircle2 className="text-emerald" size={20} />;
      case 'suspicious':
        return <AlertTriangle className="text-amber" size={20} />;
      case 'cannot_verify':
      default:
        return <HelpCircle className="text-slate" size={20} />;
    }
  };

  return (
    <div className="card-container fade-in">
      <div className="card-header justify-between">
        <div className="flex-align gap-2">
          <History className="card-header-icon" size={24} />
          <h2>Scan History</h2>
        </div>
        {records.length > 0 && (
          <button onClick={onClearHistory} className="icon-btn-danger" title="Clear History">
            <Trash2 size={18} />
          </button>
        )}
      </div>

      {records.length === 0 ? (
        <div className="empty-history-box">
          <History size={48} className="empty-icon" />
          <p className="empty-text">No scans saved on this device yet.</p>
          <span className="empty-subtext">Scanned pesticide bottles will appear here for offline access.</span>
        </div>
      ) : (
        <div className="history-list">
          {records.map((rec, idx) => (
            <div
              key={rec.verification_id || idx}
              onClick={() => onSelectRecord(rec)}
              className={`history-card-item item-${rec.verdict}`}
            >
              <div className="history-item-left">
                {getVerdictIcon(rec.verdict)}
                <div>
                  <h4 className="history-product-name">{rec.product_name || rec.scanned_payload}</h4>
                  <span className="history-timestamp">
                    {new Date(rec.created_at).toLocaleString()}
                  </span>
                </div>
              </div>
              <div className="history-item-right">
                <span className={`badge-pill badge-${rec.verdict}`}>
                  {rec.verdict.toUpperCase()}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
