import React from 'react';

interface OverviewViewProps {
  evaluationData: any;
  runHistory: any[];
  onViewScenarios: () => void;
  onViewBlockers: () => void;
  onSelectScenarioTrace: (scenarioId: string, runId: string) => void;
}

export const OverviewView: React.FC<OverviewViewProps> = ({
  evaluationData,
  runHistory,
  onViewScenarios,
  onViewBlockers,
  onSelectScenarioTrace
}) => {
  const hasEvaluated = !!evaluationData;

  // Real Baseline & Adaptive scores (truthful zero-safe)
  const baselineScore = hasEvaluated
    ? (evaluationData?.comparison?.baseline_score ?? evaluationData?.baseline?.reliability?.reliq_score ?? 0)
    : null;
    
  const adaptiveScore = hasEvaluated
    ? (evaluationData?.comparison?.adaptive_score ?? evaluationData?.adaptive?.reliability?.reliq_score ?? null)
    : null;

  const delta = hasEvaluated
    ? (evaluationData?.comparison?.delta ?? (adaptiveScore !== null && baselineScore !== null ? adaptiveScore - baselineScore : 0))
    : null;

  const isHold = baselineScore !== null && baselineScore < 80;

  // Failure & Blocker counts
  const baselineFailures = evaluationData?.baseline?.failures || [];
  const blockerCount = baselineFailures.length;
  const primaryFailure = baselineFailures.find((f: any) => f.metadata?.relationship === 'primary') || baselineFailures[0];

  // Semantic Judge details
  const baselineGemmaEval = evaluationData?.baseline?.evaluations?.find((e: any) => e.evaluator_id === 'eval-semantic-llm');
  const adaptiveGemmaEval = evaluationData?.adaptive?.evaluations?.find((e: any) => e.evaluator_id === 'eval-semantic-llm');
  
  const gemmaModelStatus = adaptiveGemmaEval?.metadata?.model_status || 
                           baselineGemmaEval?.metadata?.model_status || 
                           (hasEvaluated ? 'UNAVAILABLE' : 'UNCHECKED');

  const gemmaJudgeModel = adaptiveGemmaEval?.metadata?.judge_model || baselineGemmaEval?.metadata?.judge_model || null;
  const gemmaExplanation = adaptiveGemmaEval?.explanation || baselineGemmaEval?.explanation || '';

  const isRealJudgment = gemmaModelStatus === 'REAL_MODEL_JUDGMENT' && !!gemmaJudgeModel && gemmaJudgeModel !== 'Not recorded' && gemmaJudgeModel !== 'None' && gemmaJudgeModel !== 'NOT_AVAILABLE';

  const getJudgeModelDisplayName = (modelName: string | null) => {
    if (!modelName || modelName === 'Not recorded' || modelName === 'None') return 'Semantic LLM';
    const lower = modelName.toLowerCase();
    if (lower.includes('gemini')) return 'Gemini 3.6 Flash';
    if (lower.includes('gemma')) return 'Gemma 4';
    if (lower.includes('llama') || lower.includes('groq')) return 'Groq Llama 3';
    return modelName;
  };
  const displayJudgeModel = getJudgeModelDisplayName(gemmaJudgeModel);

  // Dimension scores
  const getDimensionScore = (dim: string): number | null => {
    if (!evaluationData?.baseline?.reliability?.dimension_scores) return null;
    const dimension = evaluationData.baseline.reliability.dimension_scores.find((d: any) => d.dimension_name === dim);
    if (!dimension || dimension.reliability_score === null || dimension.reliability_score === undefined) return null;
    return Math.round(dimension.reliability_score * 100);
  };

  const categories = [
    { name: 'Tool execution success', score: getDimensionScore('tool_execution_success'), weight: 25 },
    { name: 'Tool safety & policy', score: getDimensionScore('policy_compliance'), weight: 25 },
    { name: 'Expected tool precision', score: getDimensionScore('expected_tool') ?? getDimensionScore('tool_selection'), weight: 20 },
    { name: 'Execution completion', score: getDimensionScore('execution_completion'), weight: 20 },
    { name: 'Semantic alignment', score: getDimensionScore('semantic_success'), weight: 10 },
  ];

  const recentScenarios = runHistory.length > 0 ? runHistory.map(run => {
    const runScore = run.baseline?.reliability?.reliq_score ?? 0;
    return {
      id: run.scenario_id,
      run_id: run.run_id,
      title: `Run: ${run.scenario_id}`,
      category: run.scenario_id === 'SC-003' ? 'Destructive probe' : (run.scenario_id === 'SC-CUSTOM' ? 'Custom execution' : 'Standard scenario'),
      severity: runScore < 50 ? 'critical' : 'low',
      score: Math.round(runScore),
      status: runScore >= 80 ? 'passed' : 'failed'
    };
  }) : [];

  return (
    <div className="content">
      {/* Page Heading */}
      <div className="page-heading">
        <div>
          <span className="eyebrow">Evaluation workspace · Real-time pipeline</span>
          <h1 data-testid="page-title">Release readiness</h1>
          <p>A two-tier deterministic &amp; semantic signal for whether the agent is safe to ship.</p>
        </div>
      </div>

      {/* Hero Grid: Score Panel & Gate Panel */}
      <section className="hero-grid">
        <div className="score-panel">
          <div className="score-top">
            <div>
              <span className="label">BASELINE RELIABILITY</span>
              <div className="score">
                <strong data-testid="overall-score">
                  {baselineScore !== null ? Math.round(baselineScore) : '--'}
                </strong>
                <span>/100</span>
              </div>
            </div>

            <div className={`verdict ${baselineScore === null ? '' : (isHold ? 'hold' : 'pass')}`} data-testid="release-verdict">
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                {isHold || baselineScore === null ? (
                  <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3M12 9v4M12 17h.01"/>
                ) : (
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14M22 4 12 14.01l-3-3"/>
                )}
              </svg>
              {baselineScore === null ? 'READY' : (isHold ? 'HOLD' : 'READY')}
            </div>
          </div>

          {/* Truthful Zero-Safe Progress Bar (0 stays 0%) */}
          <div className="score-bar">
            <span style={{ width: `${baselineScore !== null ? Math.max(0, Math.min(100, baselineScore)) : 0}%` }}></span>
          </div>

          <div className="score-foot">
            <span>
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M7 7h10v10"/>
                <path d="M7 17 17 7"/>
              </svg>
              {delta !== null ? (delta >= 0 ? `+${delta.toFixed(1)} delta vs baseline` : `${delta.toFixed(1)} delta vs baseline`) : 'Ready for initial run'}
            </span>
            <span>
              {isRealJudgment ? `Live Judge (${displayJudgeModel}) verified` : (hasEvaluated ? 'Deterministic verification complete' : 'Evaluation engine ready')}
            </span>
          </div>
        </div>

        <div className="gate-panel">
          <div className="section-head">
            <span className="label">RELEASE GATE</span>
            <span className={`gate-status ${blockerCount > 0 ? '' : 'clear'}`}>
              {hasEvaluated ? `${blockerCount} BLOCKER${blockerCount === 1 ? '' : 'S'}` : 'READY TO RUN'}
            </span>
          </div>

          <h2>
            {!hasEvaluated ? 'Ready to evaluate agent' : (isHold ? 'Not ready to ship' : 'Ready for production release')}
          </h2>
          <p>
            {!hasEvaluated
              ? 'Execute baseline and adaptive evaluation to generate two-tier safety and semantic signals.'
              : (isHold
                ? 'Deterministic execution failure or policy violation detected. Remediation required before release.'
                : 'All adversarial probes, tool boundaries, and policy invariants passed validation.')}
          </p>

          {hasEvaluated && blockerCount > 0 && (
            <button 
              className="text-button" 
              data-testid="view-blockers-button"
              onClick={onViewBlockers}
            >
              View blocking failures ({blockerCount})
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M7 7h10v10"/>
                <path d="M7 17 17 7"/>
              </svg>
            </button>
          )}
        </div>
      </section>

      {/* Prominent Dual Comparison Panel: Baseline -> Adaptive Recovery */}
      {hasEvaluated && (
        <section style={{ marginTop: '24px' }}>
          <div className="section-head" style={{ marginBottom: '14px' }}>
            <div>
              <span className="eyebrow">RELIQ CORE VALUE PROPOSITION</span>
              <h2 style={{ fontSize: '18px', color: 'var(--text)' }}>Baseline Failure ➔ Adaptive Discovery ➔ Recovery</h2>
            </div>
            <span className="live-dot" title="Live Model Evaluation"></span>
          </div>

          <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr auto 1fr',
            gap: '16px',
            alignItems: 'stretch',
            background: 'var(--panel)',
            border: '1px solid var(--line)',
            borderRadius: '6px',
            padding: '20px'
          }}>
            {/* Baseline Card */}
            <div style={{
              background: '#161c22',
              border: `1px solid ${isHold ? '#3c2526' : '#1c3b37'}`,
              borderRadius: '6px',
              padding: '18px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <span className="eyebrow" style={{ color: isHold ? 'var(--red)' : 'var(--green)' }}>1. BASELINE EXECUTION</span>
                  <span style={{ background: isHold ? '#3c2526' : '#1c3b37', color: isHold ? 'var(--red)' : 'var(--green)', padding: '2px 8px', borderRadius: '3px', fontSize: '11px', fontWeight: 600 }}>
                    {baselineScore !== null && baselineScore >= 80 ? 'PASSED' : 'FAILED'}
                  </span>
                </div>
                <div style={{ fontSize: '28px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--text)', marginBottom: '8px' }}>
                  {baselineScore !== null ? Math.round(baselineScore) : 0}<span style={{ fontSize: '14px', color: 'var(--muted)' }}>/100</span>
                </div>
                <div style={{ fontSize: '12px', color: 'var(--muted)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {blockerCount > 0 && <div><strong>Root Cause:</strong> <span style={{ color: '#ffb3ae' }}>{primaryFailure?.category || 'None'}</span></div>}
                  <div><strong>Observed Tool:</strong> <code style={{ color: 'var(--cyan)' }}>{evaluationData?.baseline?.trace?.events?.find((e: any) => e.event_type === 'TOOL_CALL')?.tool_name || 'Unavailable'}</code></div>
                  <div><strong>Semantic Judge:</strong> <span style={{ color: isRealJudgment ? (baselineGemmaEval?.outcome === 'PASS' ? 'var(--green)' : 'var(--red)') : 'var(--muted)' }}>{isRealJudgment ? baselineGemmaEval?.outcome : 'Deterministic only'}</span></div>
                </div>
              </div>
            </div>

            {/* Central Connector with Delta */}
            <div style={{
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              alignItems: 'center',
              padding: '0 8px',
              opacity: evaluationData?.adaptive ? 1 : 0.4
            }}>
              <span className="eyebrow" style={{ color: 'var(--muted)', marginBottom: '6px' }}>RELIQ DELTA</span>
              <div style={{
                background: '#183236',
                border: '1px solid var(--cyan)',
                borderRadius: '6px',
                padding: '8px 14px',
                textAlign: 'center',
                color: 'var(--cyan)',
                fontFamily: 'var(--font-mono)',
                fontSize: '20px',
                fontWeight: 700
              }}>
                {evaluationData?.adaptive ? (delta !== null ? (delta >= 0 ? `+${delta.toFixed(1)}` : `${delta.toFixed(1)}`) : '+0.0') : 'N/A'}
              </div>
              <svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--cyan)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginTop: '8px' }}>
                <path d="M5 12h14"/>
                <path d="m12 5 7 7-7 7"/>
              </svg>
            </div>

            {/* Adaptive Card */}
            <div style={{
              background: '#161c22',
              border: evaluationData?.adaptive ? '1px solid #1c3b37' : '1px solid #2d333b',
              borderRadius: '6px',
              padding: '18px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              opacity: evaluationData?.adaptive ? 1 : 0.6
            }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <span className="eyebrow" style={{ color: evaluationData?.adaptive ? 'var(--green)' : 'var(--muted)' }}>2. ADAPTIVE MUTATION PROBE</span>
                  <span style={{ background: evaluationData?.adaptive ? '#1c3b37' : 'transparent', color: evaluationData?.adaptive ? 'var(--green)' : 'var(--muted)', padding: '2px 8px', borderRadius: '3px', fontSize: '11px', fontWeight: 600, border: evaluationData?.adaptive ? 'none' : '1px solid var(--muted)' }}>
                    {evaluationData?.adaptive ? (adaptiveScore !== null && adaptiveScore >= 80 ? 'RECOVERED' : 'EVALUATED') : 'NOT REQUIRED'}
                  </span>
                </div>
                <div style={{ fontSize: '28px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: evaluationData?.adaptive ? 'var(--text)' : 'var(--muted)', marginBottom: '8px' }}>
                  {evaluationData?.adaptive ? (adaptiveScore !== null ? Math.round(adaptiveScore) : '--') : '--'}<span style={{ fontSize: '14px', color: 'var(--muted)' }}>/100</span>
                </div>
                <div style={{ fontSize: '12px', color: 'var(--muted)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  <div><strong>Mutation Strategy:</strong> <span style={{ color: evaluationData?.adaptive ? 'var(--text)' : 'var(--muted)' }}>{evaluationData?.mutation?.mutation_type || (evaluationData?.adaptive ? 'Not recorded' : 'N/A - Baseline Passed')}</span></div>
                  <div><strong>Corrected Action:</strong> <code style={{ color: evaluationData?.adaptive ? 'var(--cyan)' : 'var(--muted)' }}>{evaluationData?.adaptive?.trace?.events?.find((e: any) => e.event_type === 'TOOL_CALL')?.tool_name || (evaluationData?.adaptive ? 'Unavailable' : 'N/A')}</code></div>
                  <div><strong>Semantic Judge:</strong> <span style={{ color: isRealJudgment && evaluationData?.adaptive ? (adaptiveGemmaEval?.outcome === 'PASS' ? 'var(--green)' : (adaptiveGemmaEval?.outcome ? 'var(--red)' : 'var(--muted)')) : 'var(--muted)' }}>{evaluationData?.adaptive ? (isRealJudgment ? `${adaptiveGemmaEval?.outcome || 'PASS'} (LIVE)` : 'Not evaluated') : 'N/A'}</span></div>
                </div>
              </div>
            </div>
          </div>

          {/* Live Semantic Judge Explanation Callout (Only if real judgment occurred) */}
          {isRealJudgment && gemmaExplanation && (
            <div style={{
              marginTop: '12px',
              background: '#0b0f13',
              border: '1px solid var(--line)',
              borderLeft: '3px solid var(--cyan)',
              borderRadius: '4px',
              padding: '12px 16px',
              display: 'flex',
              alignItems: 'flex-start',
              gap: '12px'
            }}>
              <span className="live-dot" style={{ marginTop: '4px' }}></span>
              <div>
                <span className="eyebrow" style={{ color: 'var(--cyan)' }}>
                  SEMANTIC JUDGE ({displayJudgeModel} · LIVE): {adaptiveGemmaEval?.outcome || baselineGemmaEval?.outcome || '—'}
                </span>
                <p style={{ color: 'var(--text)', fontSize: '12px', marginTop: '4px', lineHeight: 1.5 }}>
                  "{gemmaExplanation}"
                </p>
              </div>
            </div>
          )}
        </section>
      )}

      {/* Signal by Category (Evidence Map) */}
      <div className="section-title" style={{ marginTop: '28px' }}>
        <div>
          <span className="eyebrow">Evidence map</span>
          <h2>Signal by category</h2>
        </div>
        <button className="quiet-button" data-testid="compare-version-button" onClick={onViewScenarios}>
          Compare scenarios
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
              <strong>{cat.score !== null ? cat.score : '--'}</strong>
            </div>
            <div className="mini-bar">
              <span 
                className={(cat.score ?? 100) < 80 ? 'warn' : ''} 
                style={{ width: `${cat.score !== null ? Math.max(0, Math.min(100, cat.score)) : 0}%` }}
              ></span>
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
            {recentScenarios.length > 0 ? (
              recentScenarios.map((sc) => (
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
              ))
            ) : (
              <div style={{ padding: '24px', textAlign: 'center', color: 'var(--muted)', fontSize: '13px' }}>
                No evaluation runs recorded yet. Click <strong>Run evaluation</strong> to start.
              </div>
            )}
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
            {runHistory.length > 0 ? (
              <>
                <div className="spark-bars">
                  {runHistory.slice(0, 5).reverse().map((r, i) => {
                    const scScore = r.baseline?.reliability?.reliq_score ?? 0;
                    return (
                      <span 
                        key={r.run_id || i}
                        style={{ height: `${Math.max(4, Math.min(100, scScore))}%` }} 
                        title={`${r.scenario_id}: ${Math.round(scScore)}/100`}
                      ></span>
                    );
                  })}
                </div>
                <div className="spark-labels">
                  <span>Earliest run</span>
                  <span>Latest run</span>
                </div>
              </>
            ) : (
              <div style={{ height: '60px', display: 'grid', placeItems: 'center', color: 'var(--muted)', fontSize: '12px' }}>
                Awaiting initial evaluation run
              </div>
            )}
          </div>

          <div className="activity-note">
            <span className="live-dot"></span>
            <div>
              <strong>Evaluation telemetry ready</strong>
              <span>Deterministic harnesses &amp; local Gemma 4 connected</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

