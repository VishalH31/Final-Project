import React from 'react';
import { useTranslation } from 'react-i18next';
import { ShieldCheck, AlertCircle, PhoneCall, FileText, Check } from 'lucide-react';

export const EducationView: React.FC = () => {
  const { t } = useTranslation();

  return (
    <div className="card-container fade-in">
      <div className="card-header">
        <ShieldCheck className="card-header-icon" size={24} />
        <h2>{t('guide.title')}</h2>
      </div>

      <div className="guide-content">
        <div className="guide-card">
          <div className="guide-card-icon text-emerald">
            <Check size={24} />
          </div>
          <div>
            <h3>{t('guide.tip1Title')}</h3>
            <p>{t('guide.tip1Desc')}</p>
          </div>
        </div>

        <div className="guide-card">
          <div className="guide-card-icon text-amber">
            <AlertCircle size={24} />
          </div>
          <div>
            <h3>{t('guide.tip2Title')}</h3>
            <p>{t('guide.tip2Desc')}</p>
          </div>
        </div>

        <div className="guide-card">
          <div className="guide-card-icon text-accent">
            <FileText size={24} />
          </div>
          <div>
            <h3>{t('guide.tip3Title')}</h3>
            <p>{t('guide.tip3Desc')}</p>
          </div>
        </div>

        {/* Helpline Banner */}
        <div className="helpline-card">
          <PhoneCall size={32} className="helpline-icon" />
          <div>
            <h4>{t('guide.helplineTitle')}</h4>
            <a href="tel:18001801551" className="helpline-link">
              {t('guide.helplineNumber')}
            </a>
            <p className="helpline-subtext">Free support for farmers & agricultural extension workers</p>
          </div>
        </div>
      </div>
    </div>
  );
};
