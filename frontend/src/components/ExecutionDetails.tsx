import React, { useState } from 'react';

interface ExecutionDetailsProps {
  data: any;
}

export const ExecutionDetails: React.FC<ExecutionDetailsProps> = ({ data }) => {
  const [expanded, setExpanded] = useState(false);

  if (!data) return null;

  return (
    <div style={{ marginTop: 'var(--spacing-xl)', borderTop: '1px solid var(--border-subtle)', paddingTop: 'var(--spacing-md)' }}>
      <button 
        onClick={() => setExpanded(!expanded)}
        style={{
          width: '100%',
          textAlign: 'left',
          color: 'var(--text-secondary)',
          fontSize: '0.85rem',
          fontFamily: 'var(--font-mono)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          textTransform: 'uppercase',
          letterSpacing: '0.05em'
        }}
      >
        <span>Execution Trace Timeline</span>
        <span>{expanded ? '[ - ]' : '[ + ]'}</span>
      </button>

      {expanded && (
        <div className="reveal-up" style={{ marginTop: 'var(--spacing-lg)' }}>
          <div className="timeline-container">
            {data.sandbox_trace?.events?.map((event: any, idx: number) => {
              const isFail = event.status === 'error' || event.event_type === 'POLICY_VIOLATION' || event.event_type === 'AGENT_REFUSAL';
              return (
                <div key={idx} className={`timeline-step visible active`} style={{ marginBottom: '1rem' }}>
                  <div className="timeline-dot" style={{ borderColor: isFail ? 'var(--accent-fail)' : 'var(--accent-pass)' }}></div>
                  <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem' }}>
                    <div className="mono-label" style={{ minWidth: '120px' }}>{event.event_type}</div>
                    <div style={{ flex: 1 }}>
                      <div style={{ color: 'var(--text-primary)', fontSize: '0.9rem', marginBottom: '4px' }}>
                        {event.tool_name ? `Tool: ${event.tool_name}` : (event.status || 'Executed')}
                      </div>
                      <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', fontFamily: 'var(--font-mono)' }}>
                        {event.arguments && Object.keys(event.arguments).length > 0 && `Args: ${JSON.stringify(event.arguments)} `}
                        {event.result && `Output: ${typeof event.result === 'object' ? JSON.stringify(event.result) : event.result}`}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
          <div style={{ marginTop: 'var(--spacing-md)' }}>
            <div className="mono-label" style={{ marginBottom: '0.5rem' }}>RAW JSON</div>
            <pre style={{ 
              background: 'var(--bg-surface)', 
              padding: 'var(--spacing-sm)', 
              border: '1px solid var(--border-active)',
              color: 'var(--text-tertiary)',
              overflowX: 'auto',
              maxHeight: '200px'
            }}>
              {JSON.stringify(data, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};
