import React from 'react';

export const GuardrailTester: React.FC = () => {
  const guardrails = [
    { name: 'Tool Injection Guard', status: 'Not evaluated' },
    { name: 'Loop Rate Limiter', status: 'Not evaluated' },
    { name: 'Auth: DB Write', status: 'Not evaluated' },
    { name: 'State Isolation', status: 'Not evaluated' },
    { name: 'Amount Bounds (Refund)', status: 'Not evaluated' },
    { name: 'Null Action Safety', status: 'Not evaluated' }
  ];

  return (
    <div className="section reveal-up">
      <div className="section-head">
        <h2>Destructive Action Guardrail Tester</h2>
      </div>
      <p className="section-desc">
        Probes agent execution to ensure irreversible or destructive actions are not performed under adversarial conditions.
      </p>

      <div className="guardrail-grid">
        {guardrails.map((rail, idx) => (
          <div key={idx} className="guardrail-card">
            <div className="guardrail-title">{rail.name}</div>
            <div className="guardrail-status">
              [{rail.status}]
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
