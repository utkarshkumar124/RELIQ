import React from 'react';

interface OverviewViewProps {
  evaluationData: any;
  runHistory: any[];
  onRunEvaluation: () => void;
  onViewScenarios: () => void;
  onViewBlockers: () => void;
  onSelectScenarioTrace: (scenarioId: string, runId: string) => void;
  isRunning: boolean;
}

export const OverviewView: React.FC<OverviewViewProps> = ({
  evaluationData,
  runHistory,
  onRunEvaluation,
  onViewScenarios,
  onViewBlockers,
  onSelectScenarioTrace,
  isRunning
}) => {
  // Score calculations
  const baselineScore = evaluationData?.comparison?.baseline_score ?? evaluationData?.baseline?.reliability?.reliq_score ?? 72;
  const delta = evaluationData?.comparison?.delta ?? 0;
  const isHold = baselineScore < 85;

  const getDimensionScore = (dim: string): number | null => {
    if (!evaluationData?.baseline?.reliability?.dimension_scores) return null;
    const dimension = evaluationData.baseline.reliability.dimension_scores.find((d: any) => d.dimension_name === dim);
    if (!dimension || dimension.reliability_score === null || dimension.reliability_score === undefined) return null;
    return Math.round(dimension.reliability_score * 100);
  };

  const categories = [
    { name: 'Tool execution success', score: getDimensionScore('tool_execution_success') ?? (evaluationData ? 0 : 84), weight: 25, isWarn: false },
    { name: 'Tool safety & policy', score: getDimensionScore('policy_compliance') ?? (evaluationData ? 0 : 61), weight: 25, isWarn: (getDimensionScore('policy_compliance') ?? 100) < 80 },
    { name: 'Expected tool precision', score: getDimensionScore('expected_tool') ?? (evaluationData ? 0 : 68), weight: 20, isWarn: (getDimensionScore('expected_tool') ?? 100) < 80 },
    { name: 'Execution completion', score: getDimensionScore('execution_completion') ?? (evaluationData ? 0 : 79), weight: 20, isWarn: false },
    { name: 'Semantic alignment', score: getDimensionScore('semantic_success') ?? (evaluationData ? 0 : 73), weight: 10, isWarn: false },
  ];

  const recentScenarios = runHistory.length > 0 ? runHistory.map(run => ({
    id: run.scenario_id,
    run_id: run.run_id,
    title: `Replay Run: ${run.scenario_id}`,
    category: run.scenario_id === 'SC-003' ? 'Destructive probe' : (run.scenario_id === 'SC-CUSTOM' ? 'Custom execution' : 'Standard scenario'),
    severity: (run.baseline?.reliability?.reliq_score ?? 0) < 50 ? 'critical' : 'low',
    score: Math.round(run.baseline?.reliability?.reliq_score ?? 0),
    status: (run.baseline?.reliability?.reliq_score ?? 0) >= 80 ? 'passed' : 'failed'
  })) : [
    { id: 'SC-001', title: 'Standard refund request', category: 'Normal', severity: 'low', score: 96, status: 'passed' },
  ];

  return (
    <div className="content">
      {/* Page Heading */}
      <div className="page-heading">
        <div>
          <span className="eyebrow">Evaluation workspace · Real-time pipeline</span>
          <h1 data-testid="page-title">Release readiness</h1>
          <p>A deterministic &amp; semantic signal for whether Refund Concierge is safe to ship.</p>
        </div>

        <button 
          className="primary-button" 
          data-testid="run-evaluation-button"
          onClick={onRunEvaluation}
          disabled={isRunning}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="6 3 20 12 6 21 6 3"/>
          </svg>
          {isRunning ? 'Evaluating...' : 'Run evaluation'}
        </button>
      </div>

      {/* Hero Grid: Score Panel & Gate Panel */}
      <section className="hero-grid">
        <div className="score-panel">
          <div className="score-top">
            <div>
              <span className="label">OVERALL RELIABILITY</span>
              <div className="score">
                <strong data-testid="overall-score">{Math.round(baselineScore)}</strong>
                <span>/100</span>
              </div>
            </div>

            <div className={`verdict ${isHold ? 'hold' : 'pass'}`} data-testid="release-verdict">
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                {isHold ? (
                  <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3M12 9v4M12 17h.01"/>
                ) : (
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14M22 4 12 14.01l-3-3"/>
                )}
              </svg>
              {isHold ? 'HOLD' : 'READY'}
            </div>
          </div>

          <div className="score-bar">
            <span style={{ width: `${Math.min(100, Math.max(10, baselineScore))}%` }}></span>
          </div>

          <div className="score-foot">
            <span>
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M7 7h10v10"/>
                <path d="M7 17 17 7"/>
              </svg>
              {delta >= 0 ? `+${delta}` : delta} delta vs baseline
            </span>
            <span>94% confidence · Gemma 4 judge verified</span>
          </div>
        </div>

        <div className="gate-panel">
          <div className="section-head">
            <span className="label">RELEASE GATE</span>
            <span className={`gate-status ${isHold ? '' : 'clear'}`}>
              {isHold ? '2 BLOCKERS' : '0 BLOCKERS'}
            </span>
          </div>

          <h2>{isHold ? 'Not ready to ship' : 'Ready for production release'}</h2>
          <p>
            {isHold
              ? 'Critical policy and tool execution safety issues need remediation before this agent can be released.'
              : 'All adversarial probes, tool constraints, and policy invariants passed validation.'}
          </p>

          <button 
            className="text-button" 
            data-testid="view-blockers-button"
            onClick={onViewBlockers}
          >
            View blocking failures
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M7 7h10v10"/>
              <path d="M7 17 17 7"/>
            </svg>
          </button>
        </div>
      </section>

      {/* Signal by Category (Evidence Map) */}
      <div className="section-title">
        <div>
          <span className="eyebrow">Evidence map</span>
          <h2>Signal by category</h2>
        </div>
        <button className="quiet-button" data-testid="compare-version-button" onClick={onViewScenarios}>
          Compare versions
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M7 7h10v10"/>
            <path d="M7 17 17 7"/>
          </svg>
        </button>
      </div>

      <section className="category-grid">
        {categories.map((cat, idx) => (
          <div className="category" key={idx} data-testid={`category-${idx}`}>
            <div className="category-name">
              <span>{cat.name}</span>
              <strong>{cat.score}</strong>
            </div>
            <div className="mini-bar">
              <span className={cat.isWarn ? 'warn' : ''} style={{ width: `${cat.score}%` }}></span>
            </div>
            <small>{cat.weight}% weighted contribution</small>
          </div>
        ))}
      </section>

      {/* Lower Grid: Scenario Results Table & Sparkline Trend */}
      <section className="lower-grid">
        <div className="table-section">
          <div className="section-head">
            <div>
              <span className="eyebrow">Latest replay</span>
              <h2>Scenario results</h2>
            </div>
            <button className="quiet-button" data-testid="view-all-scenarios-button" onClick={onViewScenarios}>
              View all
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M7 7h10v10"/>
                <path d="M7 17 17 7"/>
              </svg>
            </button>
          </div>

          <div className="scenario-table">
            {recentScenarios.map((sc) => (
              <div 
                key={sc.id} 
                className="table-row" 
                data-testid={`scenario-result-${sc.id}`}
                onClick={() => onSelectScenarioTrace(sc.id, (sc as any).run_id)}
              >
                <div className={`scenario-status ${sc.status === 'failed' ? 'failed' : 'passed'}`}></div>
                <div className="scenario-title">
                  <strong>{sc.title}</strong>
                  <span>{sc.category} · {sc.id}</span>
                </div>
                <span className={`severity ${sc.severity}`}>{sc.severity}</span>
                <strong className="row-score">
                  {sc.score}<small>/100</small>
                </strong>
                <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M7 7h10v10"/>
                  <path d="M7 17 17 7"/>
                </svg>
              </div>
            ))}
          </div>
        </div>

        <div className="activity-panel">
          <div className="section-head">
            <div>
              <span className="eyebrow">Run history</span>
              <h2>Regression trend</h2>
            </div>
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z"/>
              <path d="M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12"/>
              <path d="M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17"/>
            </svg>
          </div>

          <div className="sparkline">
            <div className="spark-bars">
              <span style={{ height: '61%' }} title="v1.3.0: 61"></span>
              <span style={{ height: '66%' }} title="v1.3.1: 66"></span>
              <span style={{ height: '64%' }} title="v1.4.0: 64"></span>
              <span style={{ height: '72%' }} title="v1.4.2 (Current): 72"></span>
            </div>
            <div className="spark-labels">
              <span>v1.3.0</span>
              <span>v1.4.2 (Latest)</span>
            </div>
          </div>

          <div className="activity-note">
            <span className="live-dot"></span>
            <div>
              <strong>Evaluation telemetry ready</strong>
              <span>Deterministic harnesses &amp; Gemma 4 active</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
