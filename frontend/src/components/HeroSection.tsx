import React from 'react';

export type DemoMode = 'idle' | 'positive' | 'negative' | 'running';

export const HeroSection: React.FC = () => {
  const scrollToWorkspace = () => {
    document.getElementById('workspace')?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div className="reveal-up">
      {/* NAVBAR */}
      <nav className="navbar">
        <div className="navbar-brand">
          <span className="brand-name">RELIQ CORE</span>
          <span className="badge badge-stable">v1.0-STABLE</span>
        </div>
        <div className="navbar-status">
          <div className="status-item">
            <span className="status-label">API:</span>
            <span className="status-value green"><span className="pulse-dot"></span> ONLINE</span>
          </div>
          <div className="status-item">
            <span className="status-label">ENGINE:</span>
            <span className="status-value">ACTIVE</span>
          </div>
          <div className="status-item">
            <span className="status-label">LOCAL MODEL:</span>
            <span className="status-value blue">Not recorded</span>
          </div>
          <div className="status-item">
            <span className="status-label">TEST SUITE:</span>
            <span className="status-value green">Not evaluated</span>
          </div>
        </div>
      </nav>

      {/* HERO */}
      <div className="hero">
        <h1>RELIQ <span className="divider">|</span> AI Agent Evaluation &amp; Reliability Engine</h1>
        <p>Test autonomous agents against realistic and adversarial scenarios. Discover failure modes before they reach production.</p>
        <div className="hero-actions">
          <button className="btn-primary" onClick={scrollToWorkspace}>Evaluate an Agent</button>
          <button className="btn-outline" onClick={() => document.getElementById('architecture')?.scrollIntoView({ behavior: 'smooth' })}>View Live Evaluation</button>
        </div>
      </div>
    </div>
  );
};
