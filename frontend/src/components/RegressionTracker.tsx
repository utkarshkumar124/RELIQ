import React from 'react';
import { ConceptSection } from './ConceptSection';

export const RegressionTracker: React.FC = () => {
  return (
    <ConceptSection title="Reliability Scorecard & Regression Tracker" badge="PLANNED">
      <p>
        Continuous tracking of reliability scores over time to ensure that model updates or prompt changes do not introduce new failure modes.
      </p>
      
      <div style={{ display: 'flex', gap: 'var(--spacing-md)', marginTop: 'var(--spacing-md)' }}>
        <div style={{ flex: 1, height: '120px', background: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-tertiary)', fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>
          [ Historical Timeline Chart ]
        </div>
      </div>
    </ConceptSection>
  );
};
