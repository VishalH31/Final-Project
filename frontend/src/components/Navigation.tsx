import React from 'react';
import { useTranslation } from 'react-i18next';
import { Home, QrCode, History, BookOpen } from 'lucide-react';

export type TabType = 'home' | 'scan' | 'history' | 'guide';

interface NavigationProps {
  activeTab: TabType;
  onTabChange: (tab: TabType) => void;
}

export const Navigation: React.FC<NavigationProps> = ({ activeTab, onTabChange }) => {
  const { t } = useTranslation();

  const navItems = [
    { id: 'home', label: t('nav.home'), icon: Home },
    { id: 'scan', label: t('nav.scan'), icon: QrCode },
    { id: 'history', label: t('nav.history'), icon: History },
    { id: 'guide', label: t('nav.guide'), icon: BookOpen },
  ];

  return (
    <nav className="bottom-nav">
      {navItems.map((item) => {
        const Icon = item.icon;
        const isActive = activeTab === item.id;
        return (
          <button
            key={item.id}
            onClick={() => onTabChange(item.id as TabType)}
            className={`nav-btn ${isActive ? 'active' : ''}`}
          >
            <Icon size={22} className="nav-icon" />
            <span className="nav-label">{item.label}</span>
          </button>
        );
      })}
    </nav>
  );
};
