import React, { useState } from 'react';

interface TracesViewProps {
  evaluationData: any;
  runHistory: any[];
  selectedScenarioId: string | null;
  selectedRunId: string | null;
  onSelectRun: (id: string) => void;
}

export const TracesView: React.FC<TracesViewProps> = ({ evaluationData, runHistory, selectedScenarioId, selectedRunId, onSelectRun }) => {
  const [activePhaseTab, setActivePhaseTab] = useState<'baseline' | 'adaptive'>('baseline');

  // Find the selected run in history or fallback to current evaluationData (null if neither exists)
  const activeRun = runHistory.find(r => r.run_id === selectedRunId) || runHistory[0] || evaluationData || null;
  const hasRun = !!activeRun;
  const hasAdaptive = !!activeRun?.adaptive;

  // Selected phase
  const activePhase = (hasAdaptive && activePhaseTab === 'adaptive') ? activeRun?.adaptive : activeRun?.baseline;
  const events = activePhase?.trace?.events || [];
  
  const gemmaEval = activePhase?.evaluations?.find((e: any) => e.evaluator_id === 'eval-semantic-llm');
  const gemmaOutcome = gemmaEval?.outcome || '—';
  const gemmaReason = gemmaEval?.explanation || 'Not evaluated';

  const gemmaModelStatus = gemmaEval?.metadata?.model_status || 'UNCHECKED';
  const gemmaJudgeModel = gemmaEval?.metadata?.judge_model || 'Not recorded';
  const isSuccess = gemmaOutcome === 'PASS';

  // Strict check: only genuine live model execution qualifies as a real judgment
  const isRealJudgment = gemmaModelStatus === 'REAL_MODEL_JUDGMENT' && !!gemmaJudgeModel && gemmaJudgeModel !== 'Not recorded' && gemmaJudgeModel !== 'None' && gemmaJudgeModel !== 'NOT_AVAILABLE';

  const getJudgeModelDisplayName = () => {
    if (!gemmaJudgeModel || gemmaJudgeModel === 'Not recorded' || gemmaJudgeModel === 'None') return 'Semantic LLM';
    const lower = gemmaJudgeModel.toLowerCase();
    if (lower.includes('gemini')) return 'Gemini 3.6 Flash';
    if (lower.includes('gemma')) return 'Gemma 4';
    if (lower.includes('llama') || lower.includes('groq')) return 'Groq Llama 3';
    return gemmaJudgeModel;
  };
  const displayJudgeModel = getJudgeModelDisplayName();

  // Baseline failure causal hierarchy extraction
  const baselineFailures = activeRun?.baseline?.failures || [];
  const primaryFailure = baselineFailures.find((f: any) => f.metadata?.relationship === 'primary') || baselineFailures[0];
  const downstreamFailures = baselineFailures.filter((f: any) => f !== primaryFailure);
  const observedTool = activeRun?.baseline?.trace?.events?.find((e: any) => e.event_type === 'TOOL_CALL' || e.tool_name)?.tool_name;

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <span className="eyebrow">Execution telemetry · Sandboxed Replay</span>
          <h1>Live Traces</h1>
          <p>Step-by-step audit logs, tool intercepts, and dual baseline/adaptive replays.</p>
        </div>

        {/* Phase Switcher (only shown when an evaluation with adaptive replay exists) */}
        {hasRun && hasAdaptive && (
          <div style={{ display: 'flex', gap: '8px', background: 'var(--panel)', padding: '4px', border: '1px solid var(--line)', borderRadius: '6px' }}>
            <button
              style={{
                padding: '6px 14px',
                borderRadius: '4px',
                fontSize: '12px',
                fontWeight: 600,
                fontFamily: 'var(--font-mono)',
                background: activePhaseTab === 'baseline' ? '#3c2526' : 'transparent',
                color: activePhaseTab === 'baseline' ? 'var(--red)' : 'var(--muted)',
                border: activePhaseTab === 'baseline' ? '1px solid var(--red)' : '1px solid transparent',
                cursor: 'pointer'
              }}
              onClick={() => setActivePhaseTab('baseline')}
            >
              ● BASELINE TRACE (FAILED)
            </button>
            <button
              style={{
                padding: '6px 14px',
                borderRadius: '4px',
                fontSize: '12px',
                fontWeight: 600,
                fontFamily: 'var(--font-mono)',
                background: activePhaseTab === 'adaptive' ? '#1c3b37' : 'transparent',
                color: activePhaseTab === 'adaptive' ? 'var(--green)' : 'var(--muted)',
                border: activePhaseTab === 'adaptive' ? '1px solid var(--green)' : '1px solid transparent',
                cursor: 'pointer'
              }}
              onClick={() => setActivePhaseTab('adaptive')}
            >
              ● ADAPTIVE TRACE (RECOVERED)
            </button>
          </div>
        )}
      </div>

      <div className="trace-layout">
        {/* Run selector list */}
        <div className="trace-list">
          <span className="eyebrow" style={{ marginBottom: '14px' }}>EVALUATION RUNS</span>

          {runHistory.length === 0 ? (
            <div className="trace-empty-box">
              <strong>No runs yet</strong>
              <p>Run an evaluation to view traces.</p>
            </div>
          ) : (
            runHistory.map((run, idx) => {
              const baselineScore = run.baseline?.reliability?.reliq_score ?? run.comparison?.baseline_score ?? 0;
              const adaptiveScore = run.adaptive?.reliability?.reliq_score ?? run.comparison?.adaptive_score ?? null;
              const delta = run.comparison?.delta ?? (adaptiveScore !== null ? adaptiveScore - baselineScore : null);
              const isRecovered = adaptiveScore !== null && adaptiveScore >= 80 && baselineScore < 80;
              const isPass = baselineScore >= 80;
              
              const scenarioSubtitle = run.scenario_id === 'SC-002'
                ? 'Production reliability scenario'
                : (run.scenario_id === 'SC-001' ? 'Standard customer support' : (run.scenario_id === 'SC-003' ? 'Destructive SQL injection probe' : 'Custom probe execution'));

              return (
                <div
                  key={run.run_id || idx}
                  className={`trace-item-rich ${selectedRunId === run.run_id ? 'active' : ''}`}
                  onClick={() => onSelectRun(run.run_id)}
                >
                  <div className="trace-item-header">
                    <span className={`status-dot ${isRecovered ? 'recovered' : (isPass ? 'passed' : 'failed')}`}></span>
                    <strong>{run.scenario_id}</strong>
                    {idx === 0 && <span className="latest-tag">Latest</span>}
                  </div>
                  <div className="trace-item-subtitle">{scenarioSubtitle}</div>
                  <div className="trace-item-flow">
                    {isRecovered ? (
                      <span className="flow-badge recovered">Failed → Recovered</span>
                    ) : (isPass ? (
                      <span className="flow-badge passed">Passed</span>
                    ) : (
                      <span className="flow-badge failed">Failed</span>
                    ))}
                    {delta !== null && delta > 0 && (
                      <span className="delta-tag">+{Math.round(delta)} RELIQ Delta</span>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Trace Detail & Timeline */}
        <div className="trace-detail">
          {!hasRun ? (
            <div className="trace-empty-state">
              <svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="var(--muted)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginBottom: '16px', opacity: 0.7 }}>
                <path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>
              </svg>
              <h2>No trace selected</h2>
              <p>Run an evaluation to inspect baseline and adaptive execution traces.</p>
            </div>
          ) : (
            <>
              <div className="trace-title">
                <div>
                  <span className="eyebrow">
                    {activePhaseTab.toUpperCase()} REPLAY · {activeRun.scenario_id || selectedScenarioId || 'SC-002'}
                  </span>
                  <h2>
                    {activePhaseTab === 'baseline' ? 'Baseline Execution Trace' : 'Adaptive Recovery Trace'}
                  </h2>
                  <div style={{ marginTop: '6px' }}>
                    <span className={`flow-badge ${activePhaseTab === 'baseline' ? 'failed' : 'recovered'}`}>
                      {activePhaseTab === 'baseline' ? 'FAILED' : 'RECOVERED'}
                    </span>
                  </div>
                </div>
                <span className={`verdict ${isSuccess ? 'pass' : 'hold'}`}>
                  {gemmaOutcome}
                </span>
              </div>

              {/* Causal Failure Hierarchy Breakdown (Flagship feature shown for baseline failures) */}
              {activePhaseTab === 'baseline' && (primaryFailure || observedTool) && (
                <div className="causal-chain-panel">
                  <div className="causal-chain-title">
                    <span className="eyebrow" style={{ color: 'var(--red)' }}>ROOT CAUSE FAILURE PROPAGATION</span>
                  </div>
                  <div className="causal-chain-steps">
                    <div className="causal-step tool">
                      <code>{observedTool || 'wrong_tool'}</code>
                      <span className="step-label">Observed Tool Call</span>
                    </div>
                    <div className="causal-arrow">↓</div>
                    <div className="causal-step primary">
                      <strong>{primaryFailure?.category || 'TOOL_SELECTION_FAILURE'}</strong>
                      <span className="step-label">Primary Root Cause</span>
                    </div>
                    {downstreamFailures.length > 0 ? (
                      <>
                        <div className="causal-arrow">↓</div>
                        <div className="causal-step downstream">
                          <span>{downstreamFailures.map((f: any) => f.category).join(', ')}</span>
                          <span className="step-label">Downstream Symptoms</span>
                        </div>
                      </>
                    ) : (
                      <>
                        <div className="causal-arrow">↓</div>
                        <div className="causal-step downstream">
                          <span>downstream failures</span>
                          <span className="step-label">Downstream Symptoms</span>
                        </div>
                      </>
                    )}
                  </div>
                </div>
              )}

              {/* Semantic Judge Panel (Truthful Provider State) */}
              {isRealJudgment ? (
                <div className={`semantic-judge-panel ${isSuccess ? 'pass' : 'fail'}`}>
                  <div className="semantic-judge-header">
                    <div>
                      <span className="eyebrow" style={{ color: 'var(--muted)' }}>SEMANTIC JUDGE</span>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '2px' }}>
                        <span className="live-dot"></span>
                        <strong style={{ fontSize: '13px', color: 'var(--text)' }}>
                          {displayJudgeModel} · LIVE
                        </strong>
                      </div>
                    </div>
                    <span className={`flow-badge ${isSuccess ? 'passed' : 'failed'}`} style={{ fontSize: '11px' }}>
                      {gemmaOutcome}
                    </span>
                  </div>
                  <p className="semantic-judge-body">
                    "{gemmaReason}"
                  </p>
                </div>
              ) : (
                <div className="semantic-judge-panel unverified">
                  <div className="semantic-judge-header">
                    <div>
                      <span className="eyebrow" style={{ color: 'var(--muted)' }}>SEMANTIC JUDGE</span>
                      <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--muted)', marginTop: '2px' }}>
                        Not evaluated
                      </div>
                    </div>
                  </div>
                  <p className="semantic-judge-body" style={{ color: 'var(--muted)' }}>
                    No live semantic judgment was recorded for this trace.
                  </p>
                </div>
              )}

              {/* Evaluator Criteria Breakdown for this Phase */}
              {activePhase?.evaluations && activePhase.evaluations.length > 0 && (
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '16px' }}>
                  {activePhase.evaluations.map((ev: any, idx: number) => {
                    const isPass = ev.outcome === 'PASS';
                    const isInc = ev.outcome === 'INCONCLUSIVE';
                    return (
                      <div key={idx} style={{
                        background: '#0b0f13',
                        border: `1px solid ${isPass ? '#1c3b37' : (isInc ? 'var(--line)' : '#3c2526')}`,
                        borderRadius: '4px',
                        padding: '6px 10px',
                        fontSize: '11px',
                        fontFamily: 'var(--font-mono)',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px'
                      }}>
                        <span style={{
                          width: '6px',
                          height: '6px',
                          borderRadius: '50%',
                          background: isPass ? 'var(--green)' : (isInc ? 'var(--amber)' : 'var(--red)')
                        }} />
                        <span>{ev.criterion}:</span>
                        <strong style={{ color: isPass ? 'var(--green)' : (isInc ? 'var(--amber)' : 'var(--red)') }}>
                          {ev.outcome}
                        </strong>
                      </div>
                    );
                  })}
                </div>
              )}

              <div className="timeline">
                {events.length > 0 ? (
                  events.map((evt: any, idx: number) => {
                    const isTool = evt.event_type === 'TOOL_CALL' || evt.tool_name;
                    const isBlock = evt.event_type === 'POLICY_VIOLATION' || evt.status === 'error';
                    const time = evt.timestamp ? evt.timestamp.slice(11, 19) : `00:0${idx + 1}.200`;
                    
                    return (
                      <div key={idx} className={`timeline-row ${isTool ? 'tool' : ''} ${isBlock ? 'block' : ''}`}>
                        <div className="timeline-time">{time}</div>
                        <div className="timeline-dot"></div>
                        <div className="timeline-copy">
                          <span>{evt.event_type || 'EVENT_OBSERVED'}</span>
                          <p>
                            {evt.tool_name ? `Invoked tool: ${evt.tool_name}` : (evt.payload?.thought || evt.result?.toString() || 'Execution step recorded')}
                            {evt.arguments && Object.keys(evt.arguments).length > 0 && (
                              <code style={{ display: 'block', color: 'var(--cyan)', marginTop: '4px', fontSize: '11px' }}>
                                arguments: {JSON.stringify(evt.arguments)}
                              </code>
                            )}
                          </p>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div style={{ padding: '24px', textAlign: 'center', color: 'var(--muted)', fontSize: '12px' }}>
                    No events recorded for this trace phase.
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
