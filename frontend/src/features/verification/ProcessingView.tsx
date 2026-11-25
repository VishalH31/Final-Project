import React, { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Loader2, Database, Cpu, ShieldCheck } from 'lucide-react';

export const ProcessingView: React.FC = () => {
  const { t } = useTranslation();
  const [activeStep, setActiveStep] = useState(1);

  useEffect(() => {
    const t1 = setTimeout(() => setActiveStep(2), 600);
    const t2 = setTimeout(() => setActiveStep(3), 1200);
    const t3 = setTimeout(() => setActiveStep(4), 1800);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
    };
  }, []);

  const steps = [
    { id: 1, label: t('processing.step1'), icon: ShieldCheck },
    { id: 2, label: t('processing.step2'), icon: Database },
    { id: 3, label: t('processing.step3'), icon: Cpu },
    { id: 4, label: t('processing.step4'), icon: Loader2 },
  ];

  return (
    <div className="card-container fade-in processing-card text-center">
      <div className="spinner-wrapper">
        <Loader2 className="animate-spin text-accent" size={56} />
      </div>

      <h2 className="processing-title">Analyzing Pesticide Product...</h2>
      <p className="processing-subtitle">Verifying registry records and label authenticity</p>

      <div className="steps-list mt-5">
        {steps.map((step) => {
          const isDone = activeStep > step.id;
          const isCurrent = activeStep === step.id;
          const Icon = step.icon;

          return (
            <div
              key={step.id}
              className={`step-item ${isDone ? 'done' : ''} ${isCurrent ? 'current' : ''}`}
            >
              <div className="step-icon-circle">
                <Icon size={18} className={isCurrent ? 'animate-pulse' : ''} />
              </div>
              <span className="step-text">{step.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
