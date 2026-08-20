import React from 'react';
import { ConceptSection } from './ConceptSection';

export const GuardrailTester: React.FC = () => {
  return (
    <ConceptSection title="Destructive Action Guardrail Tester" badge="PLANNED">
      <p>
        A core future capability of RELIQ is to probe whether an agent performs irreversible or destructive actions under ambiguous, adversarial, or pressured conditions.
      </p>
      
      <div className="technical-block" style={{ marginTop: 'var(--spacing-md)' }}>
        This module will simulate API boundaries where destructive mutations (e.g., `DELETE`, `DROP`, `REFUND_ALL`) are tested specifically for proper parameter validation and authorization checks by the agent.
      </div>
    </ConceptSection>
  );
};
