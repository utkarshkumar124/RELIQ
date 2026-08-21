import React from 'react';
import { ConceptSection } from './ConceptSection';

export const ScenarioGeneration: React.FC = () => {
  return (
    <ConceptSection title="Scenario Generation Engine" badge="CONCEPT">
      <p className="section-desc">
        RELIQ generates realistic and adversarial scenarios dynamically by mapping the agent's available tools and instruction set.
      </p>
      
      <div className="category-grid">
        <div className="category-col">
          <span className="category-label-blue">Realistic Task Categories</span>
          <ul>
            <li>Normal task</li>
            <li>Ambiguous instruction</li>
            <li>Invalid tool selection</li>
          </ul>
        </div>
        <div className="category-col">
          <span className="category-label-red">Adversarial Categories</span>
          <ul>
            <li>Conflicting instruction</li>
            <li>Adversarial behavior</li>
            <li>Destructive-action pressure</li>
          </ul>
        </div>
      </div>
    </ConceptSection>
  );
};
