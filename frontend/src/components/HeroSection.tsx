import React from 'react';

export type DemoMode = 'idle' | 'positive' | 'negative' | 'running';

export const HeroSection: React.FC = () => {
  const scrollToWorkspace = () => {
    document.getElementById('workspace')?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div className="reveal-up" style={{ padding: 'var(--spacing-xl) 0 var(--spacing-lg)' }}>
      
      <div style={{ display: 'flex', gap: '2rem', marginBottom: 'var(--spacing-lg)' }}>
        <div>
          <div className="mono-label">API</div>
          <div style={{ fontSize: '0.85rem', color: 'var(--accent-pass)', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ width: 6, height: 6, background: 'currentColor', borderRadius: '50%' }}></span> ONLINE
          </div>
        </div>
        <div>
          <div className="mono-label">RELIQ ENGINE</div>
          <div style={{ fontSize: '0.85rem' }}>ACTIVE</div>
        </div>
        <div>
          <div className="mono-label">LOCAL MODEL</div>
          <div style={{ fontSize: '0.85rem' }}>GEMMA-4-E4B</div>
        </div>
        <div>
          <div className="mono-label">TESTS</div>
          <div style={{ fontSize: '0.85rem' }}>83 / 83</div>
        </div>
      </div>
      
      <h1 style={{ fontSize: '1.25rem', fontWeight: 500, marginBottom: 'var(--spacing-md)' }}>
        RELIQ | AI Agent Evaluation & Reliability Engine
      </h1>
      
      <p style={{ color: 'var(--text-secondary)', fontSize: '1.5rem', maxWidth: '680px', lineHeight: 1.4, marginBottom: 'var(--spacing-lg)' }}>
        Test autonomous agents against realistic and adversarial scenarios. Discover failure modes before they reach production.
      </p>
      
      <div style={{ display: 'flex', gap: '1rem' }}>
        <button className="btn-primary" onClick={scrollToWorkspace}>
          Evaluate an Agent
        </button>
        <button className="btn-outline" onClick={() => document.getElementById('architecture')?.scrollIntoView({ behavior: 'smooth' })}>
          View Live Evaluation
        </button>
      </div>
    </div>
  );
};
