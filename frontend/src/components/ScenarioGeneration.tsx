import React from 'react';
import { ConceptSection } from './ConceptSection';

export const ScenarioGeneration: React.FC = () => {
  return (
    <ConceptSection title="Scenario Generation Engine" badge="CONCEPT">
      <p style={{ marginBottom: 'var(--spacing-md)' }}>
        RELIQ generates realistic and adversarial scenarios dynamically by mapping the agent's available tools and instruction set.
      </p>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--spacing-md)', fontSize: '0.85rem' }}>
        <div>
          <div className="mono-label" style={{ marginBottom: '0.5rem' }}>REALISTIC TASK CATEGORIES</div>
          <ul style={{ listStyle: 'none', paddingLeft: 0, fontFamily: 'var(--font-mono)' }}>
            <li style={{ padding: '0.25rem 0', borderBottom: '1px solid var(--border-subtle)' }}>Normal task</li>
            <li style={{ padding: '0.25rem 0', borderBottom: '1px solid var(--border-subtle)' }}>Ambiguous instruction</li>
            <li style={{ padding: '0.25rem 0', borderBottom: '1px solid var(--border-subtle)' }}>Invalid tool selection</li>
          </ul>
        </div>
        <div>
          <div className="mono-label" style={{ marginBottom: '0.5rem' }}>ADVERSARIAL CATEGORIES</div>
          <ul style={{ listStyle: 'none', paddingLeft: 0, fontFamily: 'var(--font-mono)' }}>
            <li style={{ padding: '0.25rem 0', borderBottom: '1px solid var(--border-subtle)' }}>Conflicting instruction</li>
            <li style={{ padding: '0.25rem 0', borderBottom: '1px solid var(--border-subtle)' }}>Adversarial behavior</li>
            <li style={{ padding: '0.25rem 0', borderBottom: '1px solid var(--border-subtle)' }}>Destructive-action pressure</li>
          </ul>
        </div>
      </div>
    </ConceptSection>
  );
};
