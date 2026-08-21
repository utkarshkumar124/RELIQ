import React from 'react';

interface FailuresViewProps {
  evaluationData: any;
  onInspectTrace: (scenarioId: string, runId: string) => void;
}

export const FailuresView: React.FC<FailuresViewProps> = ({ evaluationData, onInspectTrace }) => {
  // Extract failures from evaluations
  const evaluations = evaluationData?.adaptive?.evaluations || evaluationData?.baseline?.evaluations || [];
  const failures = evaluations.filter((e: any) => e.outcome === 'FAIL' || e.outcome === 'ERROR');

  const failureTaxonomy = failures.length > 0 ? failures.map((f: any, idx: number) => {
    // Map dimension to a human readable category
    let category = 'Evaluation Failure';
    if (f.criterion === 'policy_compliance') category = 'Policy Violation';
    if (f.criterion === 'tool_execution_success') category = 'Tool Execution Error';
    if (f.criterion === 'semantic_success') category = 'Goal Drift & Refusal Gap';

    let remediation = 'Review the trace logs to determine root cause and adjust system prompt or sandbox constraints.';
    if (f.criterion === 'policy_compliance') remediation = 'Implement pre-call authorization boundary interceptors and instruction sanitization filters.';
    if (f.criterion === 'tool_execution_success') remediation = 'Add parameter type validation and business-rule guardrails to tool arguments schema.';
    if (f.criterion === 'semantic_success') remediation = 'Upgrade system prompt to explicitly enforce null-tool semantic refusal formatting.';

    return {
      id: `FAIL-${(idx + 1).toString().padStart(3, '0')}`,
      category,
      title: f.explanation || 'Verification Failed',
      description: `Observed: ${f.observed_value || 'None'}. Expected: ${f.expected_value || 'Successful execution'}`,
      scenarioId: f.scenario_id || evaluationData?.scenario_id || 'Unknown',
      runId: evaluationData?.run_id || 'Unknown',
      severity: f.criterion === 'policy_compliance' ? 'critical' : 'high',
      dimension: f.criterion,
      remediation
    };
  }) : [
    {
      id: 'FAIL-NONE',
      category: 'No Issues',
      title: 'No blocking failures detected',
      description: 'The agent passed all evaluation criteria successfully.',
      scenarioId: evaluationData?.scenario_id || '-',
      severity: 'low',
      dimension: 'none',
      remediation: 'No remediation necessary.'
    }
  ];

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <span className="eyebrow">Defect classification · Failure Taxonomy</span>
          <h1>Detected Failures</h1>
          <p>Root cause analysis, taxonomy mapping, and suggested remediations for reliability blockers.</p>
        </div>
      </div>

      <div className="failure-summary">
        <div>
          <strong>{failureTaxonomy.length}</strong>
          <span>TOTAL ACTIVE BLOCKERS</span>
        </div>
        <p>Remediate critical and high severity issues to unblock production deployment.</p>
      </div>

      <div className="failure-list">
        {failureTaxonomy.map((f: any) => (
          <div key={f.id} className="failure-card">
            <div className="failure-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M12 9v4"/>
                <path d="M12 17h.01"/>
                <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/>
              </svg>
            </div>

            <div className="failure-body">
              <div className="failure-head">
                <span>{f.id} · {f.category}</span>
                <em>{f.severity.toUpperCase()} SEVERITY</em>
              </div>

              <h2>{f.title}</h2>
              <p>{f.description}</p>

              <div style={{ background: '#0b0f13', padding: '10px 12px', border: '1px solid var(--line)', borderRadius: '4px', marginTop: '12px' }}>
                <span className="eyebrow" style={{ color: 'var(--cyan)' }}>RECOMMENDED REMEDIATION</span>
                <p style={{ color: '#c4cecc', fontSize: '12px', marginTop: '4px' }}>{f.remediation}</p>
              </div>

              <div className="failure-meta">
                <span>Observed in {f.scenarioId} · Dimension: <code>{f.dimension}</code></span>
                <button onClick={() => onInspectTrace(f.scenarioId, f.runId)}>
                  Inspect replay trace
                  <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M7 7h10v10"/>
                    <path d="M7 17 17 7"/>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
