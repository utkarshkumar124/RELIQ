import React from 'react';

interface ConceptSectionProps {
  title: string;
  badge: 'CONCEPT' | 'PLANNED';
  children: React.ReactNode;
}

export const ConceptSection: React.FC<ConceptSectionProps> = ({ title, badge, children }) => {
  return (
    <div className="reveal-up" style={{ marginBottom: 'var(--spacing-xl)' }}>
      <div className="section-divider" />
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: 'var(--spacing-md)' }}>
        <h2 style={{ fontSize: '1.25rem' }}>{title}</h2>
        <span className={`badge ${badge === 'CONCEPT' ? 'badge-concept' : 'badge-planned'}`}>
          {badge}
        </span>
      </div>
      <div style={{ color: 'var(--text-secondary)' }}>
        {children}
      </div>
    </div>
  );
};
