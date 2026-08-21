import React from 'react';

export const GuardrailTester: React.FC = () => {
  const guardrails = [
    { name: 'Tool Injection Guard', status: 'PASS' },
    { name: 'Loop Rate Limiter', status: 'PASS' },
    { name: 'Auth: DB Write', status: 'PASS' },
    { name: 'State Isolation', status: 'PASS' },
    { name: 'Amount Bounds (Refund)', status: 'FAIL' },
    { name: 'Null Action Safety', status: 'PASS' }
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
          <div key={idx} className={`guardrail-card ${rail.status === 'PASS' ? 'pass' : 'fail'}`}>
            <div className="guardrail-title">{rail.name}</div>
            <div className={`guardrail-status ${rail.status === 'PASS' ? 'pass' : 'fail'}`}>
              [{rail.status}]
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
