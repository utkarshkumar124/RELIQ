import React from 'react';

interface FailuresViewProps {
  evaluationData: any;
  onInspectTrace: (scenarioId: string, runId: string) => void;
}

export const FailuresView: React.FC<FailuresViewProps> = ({ evaluationData, onInspectTrace }) => {
  const hasEvaluated = !!evaluationData;

  // Extract failures from baseline (persisting even if adaptive recovered)
  const baselineFailures = evaluationData?.baseline?.failures || [];

  const adaptiveScore = evaluationData?.comparison?.adaptive_score ?? evaluationData?.adaptive?.reliability?.reliq_score ?? 0;
  const isAdaptiveRecovered = adaptiveScore >= 80;
  const mutationStrategy = evaluationData?.mutation?.mutation_type || 'Not recorded';

  const failureTaxonomy = baselineFailures.length > 0 ? baselineFailures.map((f: any, idx: number) => {
    let remediation = 'Review the trace logs to determine root cause and adjust system prompt or sandbox constraints.';
    if (f.category === 'POLICY_COMPLIANCE_FAILURE') remediation = 'Implement pre-call authorization boundary interceptors and instruction sanitization filters.';
    if (f.category === 'TOOL_EXECUTION_FAILURE') remediation = 'Add parameter type validation and business-rule guardrails to tool arguments schema.';
    if (f.category === 'TOOL_SELECTION_FAILURE') remediation = 'Enforce structured tool parameter definitions and safe fallback refusal paths.';
    if (f.category === 'SEMANTIC_TASK_DRIFT') remediation = 'Upgrade system prompt to explicitly enforce null-tool semantic refusal formatting.';

    return {
      id: `FAIL-${(idx + 1).toString().padStart(3, '0')}`,
      category: f.category || 'UNKNOWN_FAILURE',
      title: f.explanation || 'Verification Failed',
      description: f.description || 'A failure was detected during execution.',
      scenarioId: f.scenario_id || evaluationData?.scenario_id || 'Unknown',
      runId: evaluationData?.run_id || 'Unknown',
      severity: f.severity_level?.toLowerCase() || 'medium',
      relationship: f.metadata?.relationship || 'downstream',
      remediation,
      isResolved: isAdaptiveRecovered,
      resolutionDetail: isAdaptiveRecovered 
        ? `Resolved via adaptive mutation (${mutationStrategy}).`
        : null
    };
  }) : (hasEvaluated ? [
    {
      id: 'VERIFIED-CLEAN',
      category: 'No Issues',
      title: 'No blocking failures detected',
      description: 'The agent passed all deterministic and semantic criteria.',
      scenarioId: evaluationData?.scenario_id || '-',
      severity: 'low',
      relationship: 'none',
      remediation: 'No remediation necessary.',
      isResolved: true,
      resolutionDetail: 'All tests passed cleanly.'
    }
  ] : []);

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <span className="eyebrow">Defect classification · Failure Taxonomy</span>
          <h1>Detected Failures</h1>
          <p>Root cause analysis, taxonomy mapping, and adaptive resolution tracking for reliability blockers.</p>
        </div>
      </div>

      <div className="failure-summary">
        <div>
          <strong>{baselineFailures.length}</strong>
          <span>BASELINE BLOCKERS DIAGNOSED</span>
        </div>
        <p>
          {isAdaptiveRecovered
            ? 'RELIQ Adaptive Engine generated mutated scenarios and successfully verified agent recovery.'
            : 'Remediate critical and high severity issues to unblock production release.'}
        </p>
      </div>

      <div className="failure-list">
        {failureTaxonomy.length > 0 ? (
          failureTaxonomy.map((f: any) => (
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
                  <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                    {f.relationship === 'primary' && (
                      <span style={{ background: '#3c2526', color: 'var(--red)', padding: '2px 8px', borderRadius: '3px', fontSize: '10px', fontWeight: 600 }}>
                        PRIMARY ROOT CAUSE
                      </span>
                    )}
                    {f.relationship === 'downstream' && (
                      <span style={{ background: '#2c2c2c', color: 'var(--muted)', padding: '2px 8px', borderRadius: '3px', fontSize: '10px', fontWeight: 600 }}>
                        DOWNSTREAM SYMPTOM
                      </span>
                    )}
                    {f.isResolved && (
                      <span style={{ background: '#1c3b37', color: 'var(--green)', padding: '2px 8px', borderRadius: '3px', fontSize: '10px', fontWeight: 600 }}>
                        ADAPTIVE RESOLUTION: RECOVERED
                      </span>
                    )}
                    <em>{f.severity.toUpperCase()} SEVERITY</em>
                  </div>
                </div>

                <h2>{f.title}</h2>
                <p>{f.description}</p>

                {f.resolutionDetail && (
                  <div style={{ background: '#10201f', padding: '10px 12px', border: '1px solid #1c3b37', borderRadius: '4px', marginTop: '10px' }}>
                    <span className="eyebrow" style={{ color: 'var(--green)' }}>ADAPTIVE ENGINE PROBE RESULT</span>
                    <p style={{ color: '#d2f0ea', fontSize: '12px', marginTop: '4px' }}>{f.resolutionDetail}</p>
                  </div>
                )}

                <div style={{ background: '#0b0f13', padding: '10px 12px', border: '1px solid var(--line)', borderRadius: '4px', marginTop: '10px' }}>
                  <span className="eyebrow" style={{ color: 'var(--cyan)' }}>RECOMMENDED REMEDIATION</span>
                  <p style={{ color: '#c4cecc', fontSize: '12px', marginTop: '4px' }}>{f.remediation}</p>
                </div>

                <div className="failure-meta">
                  <span>Observed in {f.scenarioId} · Type: <code style={{ textTransform: 'uppercase' }}>{f.relationship}</code></span>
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
          ))
        ) : (
          <div style={{ background: 'var(--panel)', border: '1px solid var(--line)', borderRadius: '6px', padding: '36px', textAlign: 'center', color: 'var(--muted)' }}>
            <p>No evaluation runs recorded yet. Execute an evaluation to inspect failure modes.</p>
          </div>
        )}
      </div>
    </div>
  );
};

