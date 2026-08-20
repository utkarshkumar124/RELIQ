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
        <span>Technical Inspector</span>
        <span>{expanded ? '[ - ]' : '[ + ]'}</span>
      </button>

      {expanded && (
        <div className="reveal-up" style={{ marginTop: 'var(--spacing-sm)' }}>
          <pre style={{ 
            background: 'var(--bg-surface)', 
            padding: 'var(--spacing-sm)', 
            border: '1px solid var(--border-active)',
            color: 'var(--text-tertiary)',
            overflowX: 'auto',
            maxHeight: '400px'
          }}>
            {JSON.stringify(data, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};
