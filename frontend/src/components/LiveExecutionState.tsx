import React, { useState, useEffect } from 'react';

export const LiveExecutionState: React.FC = () => {
  const [phase, setPhase] = useState(0);
  
  const phases = [
    "Executing agent...",
    "Collecting evidence...",
    "Analyzing gap...",
    "Applying adaptive mutation...",
    "Semantic judge: Gemma 4...",
    "Computing reliability delta..."
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setPhase((prev) => (prev + 1) % phases.length);
    }, 1500);
    return () => clearInterval(timer);
  }, [phases.length]);

  return (
    <div className="reveal-up" style={{ padding: 'var(--spacing-md) 0', color: 'var(--text-secondary)' }}>
      <div className="mono-label" style={{ marginBottom: '0.5rem' }}>EVALUATION IN PROGRESS</div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', fontFamily: 'var(--font-mono)' }}>
        <div className="pulse" style={{ width: 8, height: 8, background: 'var(--text-primary)', borderRadius: '50%' }}></div>
        {phases[phase]}
      </div>
    </div>
  );
};
