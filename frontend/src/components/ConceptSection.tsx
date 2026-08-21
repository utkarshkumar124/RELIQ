import React from 'react';

interface ConceptSectionProps {
  title: string;
  badge: 'CONCEPT' | 'PLANNED';
  children: React.ReactNode;
}

export const ConceptSection: React.FC<ConceptSectionProps> = ({ title, badge, children }) => {
  return (
    <div className="section reveal-up">
      <div className="section-head">
        <h2>{title}</h2>
        <span className={`badge ${badge === 'CONCEPT' ? 'badge-concept' : 'badge-planned'}`}>
          {badge}
        </span>
      </div>
      {children}
    </div>
  );
};
