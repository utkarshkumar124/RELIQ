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

  // Find the selected run in history or fallback to current evaluationData
  const activeRun = runHistory.find(r => r.run_id === selectedRunId) || runHistory[0] || evaluationData;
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

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <span className="eyebrow">Execution telemetry · Sandboxed Replay</span>
          <h1>Live Traces</h1>
          <p>Step-by-step audit logs, tool intercepts, and dual baseline/adaptive replays.</p>
        </div>

        {/* Phase Switcher */}
        {hasAdaptive && (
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
                border: activePhaseTab === 'baseline' ? '1px solid var(--red)' : '1px solid transparent'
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
                border: activePhaseTab === 'adaptive' ? '1px solid var(--green)' : '1px solid transparent'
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

          {runHistory.length === 0 && (
            <div className="trace-item active">
              <div className="scenario-status passed"></div>
              <div>
                <strong>No runs yet</strong>
                <small>Run an evaluation to view traces.</small>
              </div>
            </div>
          )}

          {runHistory.map((run, idx) => {
            const runScore = run.baseline?.reliability?.reliq_score ?? 0;
            const runSuccess = runScore >= 80;
            return (
              <div
                key={run.run_id}
                className={`trace-item ${selectedRunId === run.run_id ? 'active' : ''}`}
                onClick={() => onSelectRun(run.run_id)}
              >
                <div className={`scenario-status ${runSuccess ? 'passed' : 'failed'}`}></div>
                <div>
                  <strong>{run.scenario_id} {idx === 0 ? '(Latest)' : ''}</strong>
                  <small>Score: {Math.round(runScore)}/100 · {runSuccess ? 'PASS' : 'INTERCEPTED'}</small>
                </div>
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="m9 18 6-6-6-6"/>
                </svg>
              </div>
            );
          })}
        </div>

        {/* Trace Detail & Timeline */}
        <div className="trace-detail">
          <div className="trace-title">
            <div>
              <span className="eyebrow">
                {activePhaseTab.toUpperCase()} REPLAY · {activeRun?.scenario_id || selectedScenarioId || 'SC-001'}
              </span>
              <h2>
                {activePhaseTab === 'baseline' ? 'Baseline Execution Trace (Failed)' : 'Adaptive Recovery Trace (Passed)'}
              </h2>
            </div>
            <span className={`verdict ${isSuccess ? 'pass' : 'hold'}`}>
              {gemmaOutcome}
            </span>
          </div>

          <div className={`trace-alert ${isSuccess ? 'success' : ''}`}>
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              {isSuccess ? (
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14M22 4 12 14.01l-3-3"/>
              ) : (
                <path d="M12 9v4M12 17h.01M21.73 18l-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/>
              )}
            </svg>
            <div>
              <strong>
                Gemma 4 Semantic Judge ({gemmaJudgeModel}) Verdict: {gemmaOutcome} 
                <span style={{ fontSize: '11px', marginLeft: '6px', color: isSuccess ? 'var(--green)' : '#ffb3ae' }}>
                  [{gemmaModelStatus}]
                </span>
              </strong>
              <span>"{gemmaReason}"</span>
            </div>
          </div>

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
        </div>
      </div>
    </div>
  );
};

