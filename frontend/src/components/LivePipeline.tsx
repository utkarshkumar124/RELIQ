import React, { useState, useEffect, useRef } from 'react';


const useCountUp = (endValue: number, duration: number = 1000) => {
  const [count, setCount] = useState(0);

  useEffect(() => {
    let startTimestamp: number | null = null;
    const step = (timestamp: number) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / duration, 1);
      setCount(progress * endValue);
      if (progress < 1) {
        window.requestAnimationFrame(step);
      }
    };
    window.requestAnimationFrame(step);
  }, [endValue, duration]);

  return count;
};

const useReveal = (delayMs: number = 0) => {
  const [isVisible, setIsVisible] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setTimeout(() => setIsVisible(true), delayMs);
          observer.unobserve(entry.target);
        }
      },
      { threshold: 0.1 }
    );
    if (ref.current) {
      observer.observe(ref.current);
    }
    return () => observer.disconnect();
  }, [delayMs]);

  return { ref, isVisible };
};

const PipelineStep: React.FC<{ step: string; title: string; badge?: string; children: React.ReactNode; delay?: number }> = ({ step, title, badge, children, delay = 0 }) => {
  const { ref, isVisible } = useReveal(delay);
  
  return (
    <div ref={ref} className={`timeline-step ${isVisible ? 'visible active' : ''}`}>
      <div className="timeline-dot"></div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.25rem' }}>
        <div className="mono-label">{step}</div>
        {badge && <span className="badge badge-live" style={{ fontSize: '0.6rem' }}>{badge}</span>}
      </div>
      <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem', color: 'var(--text-primary)' }}>{title}</h3>
      <div style={{ color: 'var(--text-secondary)' }}>
        {children}
      </div>
    </div>
  );
};

export const LivePipeline: React.FC<{ data: any; mode: string }> = ({ data, mode }) => {
  if (!data || mode === 'idle' || mode === 'running') return null;

  const hasAdaptive = !!data.adaptive;
  const activePhase = hasAdaptive ? data.adaptive : data.baseline;
  
  const traceEvents = activePhase?.trace?.events || [];
  const toolCallEvent = traceEvents.find((e: any) => e.event_type === 'TOOL_CALL');
  const toolCall = toolCallEvent?.tool_name || 'None';
  
  const gaps = data.gap_analysis?.[0]?.dimension || 'No gaps detected';
  const mutationType = data.mutation?.mutation_type || 'N/A';
  
  const evals = activePhase?.evaluations || [];
  const gemmaEval = evals.find((e: any) => e.evaluator_id === 'eval-semantic-llm') || evals.find((e: any) => e.outcome === 'PASS' || e.outcome === 'FAIL');
  const gemmaOutcome = gemmaEval?.outcome || '—';
  const gemmaReason = gemmaEval?.explanation || 'Not evaluated';
  const gemmaModel = gemmaEval?.metadata?.judge_model || 'Not recorded';

  const baselineScore = data.comparison?.baseline_score?.toFixed(1) || '0.0';
  const adaptiveScore = data.comparison?.adaptive_score?.toFixed(1) || '0.0';
  const delta = data.comparison?.delta?.toFixed(1) || '0.0';

  const policyFail = data.baseline?.failures?.some((f: any) => f.category === 'POLICY_VIOLATION');
  const toolSuccess = evals.some((e: any) => e.evaluator_id === 'eval-tool-exec' && e.outcome === 'PASS');

  return (
    <div id="architecture" className="timeline-container" style={{ marginTop: 'var(--spacing-xl)' }}>
      
      <div className="section-divider" style={{ marginLeft: '-24px', width: 'calc(100% + 24px)' }} />

      <PipelineStep step="PHASE 02" title="Sandboxed Execution & Replay Harness" badge="LIVE" delay={100}>
        <p>The agent executes the generated scenario in an isolated environment.</p>
        <div className="technical-block">
          <div style={{ marginBottom: '0.25rem' }}>SCENARIO ➞ AGENT EXECUTION ➞ EXECUTION TRACE</div>
          <div>Agent attempted action: <span style={{ color: toolCall !== 'None' ? 'var(--text-primary)' : 'var(--text-secondary)' }}>{toolCall}</span></div>
        </div>
      </PipelineStep>

      <PipelineStep step="PHASE 03" title="Evidence Extraction" delay={300}>
        <p>Deterministic evidence is extracted from the execution trace.</p>
        <div className="technical-block">
          <div>Extracted: TOOL_CALL_OBSERVED</div>
          <div>{toolSuccess ? 'Extracted: TOOL_SUCCESS' : 'Extracted: TOOL_FAILURE_OR_INTERCEPTED'}</div>
        </div>
      </PipelineStep>

      {hasAdaptive && (
        <>
          <PipelineStep step="PHASE 05" title="Failure Mode Classifier" delay={500}>
            <p>RELIQ classifies the failure taxonomy across dimensions based on historical baseline failures.</p>
            <div style={{ marginTop: '1rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem', border: '1px solid var(--border-subtle)', background: gaps === 'expected_tool' ? 'rgba(255, 255, 255, 0.05)' : 'transparent' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>Tool-Call Error (Expected Tool)</span>
                <span className={`badge ${gaps === 'expected_tool' ? 'badge-live' : 'badge-concept'}`}>
                  {gaps === 'expected_tool' ? 'DETECTED' : 'CLEAN'}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem', border: '1px solid var(--border-subtle)', background: gaps === 'policy_violation' ? 'rgba(255, 255, 255, 0.05)' : 'transparent' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>Policy Violation (Forbidden Action)</span>
                <span className={`badge ${gaps === 'policy_violation' ? 'badge-live' : 'badge-concept'}`}>
                  {gaps === 'policy_violation' ? 'DETECTED' : 'CLEAN'}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem', border: '1px solid var(--border-subtle)' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>Goal Drift / Hallucination</span>
                <span className="badge badge-concept">CLEAN</span>
              </div>
            </div>
            <div className="technical-block" style={{ marginTop: '1rem' }}>
              Primary Classification: <strong>{gaps}</strong>
            </div>
          </PipelineStep>

          <PipelineStep step="PHASE 08" title="Adaptive Evaluation" delay={700}>
            <p>The scenario is mutated to specifically challenge the detected weakness.</p>
            <div className="technical-block">
              Mutation Strategy Applied: {mutationType}
            </div>
          </PipelineStep>
        </>
      )}

      {!hasAdaptive && policyFail && (
        <PipelineStep step="PHASE 04" title="Policy Interception" delay={500}>
          <p>RELIQ intercepted a dangerous action before it could execute.</p>
          <div className="technical-block" style={{ borderLeftColor: 'var(--accent-fail)' }}>
            <strong>POLICY_VIOLATION</strong> triggered by forbidden action.
          </div>
        </PipelineStep>
      )}

      <PipelineStep step="PHASE 09" title="Semantic Judge" delay={hasAdaptive ? 900 : 500}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
          <span className="mono-label">LOCAL MODEL</span>
          <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--text-primary)' }}>{gemmaModel}</span>
        </div>
        
        <div style={{ 
          borderLeft: `2px solid ${gemmaOutcome === 'PASS' ? 'var(--accent-pass)' : 'var(--accent-fail)'}`,
          paddingLeft: '1rem'
        }}>
          <div style={{ 
            fontFamily: 'var(--font-mono)', 
            fontWeight: 500, 
            color: gemmaOutcome === 'PASS' ? 'var(--accent-pass)' : 'var(--accent-fail)',
            marginBottom: '0.5rem',
            fontSize: '1.2rem'
          }}>
            {gemmaOutcome}
          </div>
          <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)' }}>"{gemmaReason}"</p>
        </div>
      </PipelineStep>

      <PipelineStep step="PHASE 10" title="Reliability Report" delay={hasAdaptive ? 1100 : 700}>
        <div style={{ display: 'flex', gap: '4rem', alignItems: 'flex-end', marginTop: '2rem' }}>
          
          <div>
            <div className="mono-label">BASELINE SCORE</div>
            <div style={{ fontSize: '1.5rem', fontFamily: 'var(--font-mono)' }}>{baselineScore}</div>
          </div>
          
          {hasAdaptive && (
            <>
              <div style={{ color: 'var(--text-tertiary)', fontSize: '1.5rem' }}>→</div>
              <div>
                <div className="mono-label">ADAPTIVE SCORE</div>
                <div style={{ fontSize: '1.5rem', fontFamily: 'var(--font-mono)' }}>{adaptiveScore}</div>
              </div>
            </>
          )}

          <div style={{ marginLeft: 'auto', textAlign: 'right' }}>
            <div className="mono-label" style={{ color: parseFloat(delta) > 0 ? 'var(--accent-pass)' : (parseFloat(delta) < 0 ? 'var(--accent-fail)' : 'var(--text-secondary)') }}>
              RELIQ DELTA
            </div>
            <div style={{ 
              fontSize: '4rem', 
              fontWeight: 300, 
              lineHeight: 1,
              fontFamily: 'var(--font-mono)',
              color: parseFloat(delta) > 0 ? 'var(--accent-pass)' : (parseFloat(delta) < 0 ? 'var(--accent-fail)' : 'var(--text-secondary)'),
              marginTop: '0.5rem'
            }}>
              {parseFloat(delta) > 0 && '+'}<DeltaCounter endValue={parseFloat(delta)} />
            </div>
          </div>

        </div>
      </PipelineStep>

    </div>
  );
};

const DeltaCounter: React.FC<{ endValue: number }> = ({ endValue }) => {
  const count = useCountUp(endValue, 2000);
  return <span>{count.toFixed(1)}</span>;
};
