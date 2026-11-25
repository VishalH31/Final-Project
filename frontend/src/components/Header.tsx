import React from 'react';
import { useTranslation } from 'react-i18next';
import { ShieldCheck, Languages } from 'lucide-react';

interface HeaderProps {
  currentLang: string;
  onLanguageToggle: () => void;
}

export const Header: React.FC<HeaderProps> = ({ currentLang, onLanguageToggle }) => {
  const { t } = useTranslation();

  return (
    <header className="header-bar">
      <div className="header-logo-group">
        <div className="shield-icon-wrapper">
          <ShieldCheck className="shield-icon" size={26} />
        </div>
        <div>
          <h1 className="header-title">{t('appName')}</h1>
          <p className="header-subtitle">{t('subtitle')}</p>
        </div>
      </div>

      <div className="header-actions">
        <button
          onClick={onLanguageToggle}
          className="lang-toggle-btn"
          title="Switch Language / भाषा बदलें"
        >
          <Languages size={18} />
          <span className="lang-text">{currentLang === 'en' ? 'हिंदी' : 'English'}</span>
        </button>
      </div>
    </header>
  );
};
