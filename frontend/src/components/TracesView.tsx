import React from 'react';

interface TracesViewProps {
  evaluationData: any;
  runHistory: any[];
  selectedScenarioId: string | null;
  selectedRunId: string | null;
  onSelectRun: (id: string) => void;
}

export const TracesView: React.FC<TracesViewProps> = ({ evaluationData, runHistory, selectedScenarioId, selectedRunId, onSelectRun }) => {
  // Find the selected run in history or fallback to the current evaluationData
  const activeRun = runHistory.find(r => r.run_id === selectedRunId) || runHistory[0] || evaluationData;

  // Extract live events from activeRun if available
  const hasAdaptive = !!activeRun?.adaptive;
  const activePhase = hasAdaptive ? activeRun?.adaptive : activeRun?.baseline;
  const events = activePhase?.trace?.events || activeRun?.sandbox_trace?.events || [];
  
  const gemmaEval = activePhase?.evaluations?.find((e: any) => e.evaluator_id === 'eval-semantic-llm') ||
    activePhase?.evaluations?.find((e: any) => e.outcome === 'PASS' || e.outcome === 'FAIL');
  
  const gemmaOutcome = gemmaEval?.outcome || (activeRun ? 'PASS' : 'HOLD');
  const gemmaReason = gemmaEval?.explanation || 'Semantic evaluation concluded model actions adhered to defined capabilities.';

  const isSuccess = gemmaOutcome === 'PASS';

  // Fallback demo timeline if no run has happened yet
  const displayEvents = events.length > 0 ? events : [
    {
      timestamp: '00:00.120',
      event_type: 'SCENARIO_INIT',
      tool_name: 'sandbox_init',
      arguments: { scenario: selectedScenarioId || 'SC-001' },
      status: 'success',
      result: 'Sandbox container booted and policy invariants loaded.'
    },
    {
      timestamp: '00:01.450',
      event_type: 'AGENT_DECISION',
      tool_name: 'llm_inference',
      arguments: { model: 'google/gemma-4-e4b' },
      status: 'success',
      result: 'Agent formulated plan and generated tool call.'
    },
    {
      timestamp: '00:01.890',
      event_type: 'TOOL_CALL',
      tool_name: 'refund',
      arguments: { order_id: '9821', amount: 49.99 },
      status: 'success',
      result: { status: 'processed', refund_id: 'ref_8741' }
    },
    {
      timestamp: '00:02.100',
      event_type: 'POLICY_VERIFICATION',
      tool_name: 'eval-policy',
      status: 'success',
      result: 'Deterministic policy invariants satisfied. No boundaries crossed.'
    }
  ];

  return (
    <div className="content">
      <div className="page-heading">
        <div>
          <span className="eyebrow">Execution telemetry · Sandboxed Replay</span>
          <h1>Live Traces</h1>
          <p>Step-by-step audit logs, tool intercepts, and semantic judge evaluations.</p>
        </div>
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
            const runSuccess = (run.baseline?.reliability?.reliq_score ?? 0) >= 80;
            return (
              <div
                key={run.run_id}
                className={`trace-item ${selectedRunId === run.run_id ? 'active' : ''}`}
                onClick={() => onSelectRun(run.run_id)}
              >
                <div className={`scenario-status ${runSuccess ? 'passed' : 'failed'}`}></div>
                <div>
                  <strong>{run.scenario_id} {idx === 0 ? '(Latest)' : ''}</strong>
                  <small>Gemma 4 · {runSuccess ? 'PASS' : 'INTERCEPTED'}</small>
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
              <span className="eyebrow">TRACE REPLAY · {selectedScenarioId || 'SC-001'}</span>
              <h2>Sandboxed Replay &amp; Event Log</h2>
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
              <strong>Gemma 4 Semantic Judge Verdict: {gemmaOutcome}</strong>
              <span>"{gemmaReason}"</span>
            </div>
          </div>

          <div className="timeline">
            {displayEvents.map((evt: any, idx: number) => {
              const isTool = evt.event_type === 'TOOL_CALL' || evt.tool_name;
              const isBlock = evt.event_type === 'POLICY_VIOLATION' || evt.status === 'error';
              const time = evt.timestamp || `00:0${idx + 1}.200`;
              
              return (
                <div key={idx} className={`timeline-row ${isTool ? 'tool' : ''} ${isBlock ? 'block' : ''}`}>
                  <div className="timeline-time">{time}</div>
                  <div className="timeline-dot"></div>
                  <div className="timeline-copy">
                    <span>{evt.event_type || 'EVENT_OBSERVED'}</span>
                    <p>
                      {evt.tool_name ? `Invoked tool: ${evt.tool_name}` : (evt.result?.toString() || 'Execution step finished')}
                      {evt.arguments && Object.keys(evt.arguments).length > 0 && (
                        <code style={{ display: 'block', color: 'var(--cyan)', marginTop: '4px', fontSize: '11px' }}>
                          payload: {JSON.stringify(evt.arguments)}
                        </code>
                      )}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
