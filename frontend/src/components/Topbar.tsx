import React from 'react';

interface TopbarProps {
  activeTab: string;
  onRunEvaluation: () => void;
  onOpenReport: () => void;
  isRunning: boolean;
}

export const Topbar: React.FC<TopbarProps> = ({ activeTab, onRunEvaluation, onOpenReport, isRunning }) => {
  const formatTabName = (tab: string) => {
    switch (tab) {
      case 'overview': return 'Overview';
      case 'scenarios': return 'Scenarios';
      case 'traces': return 'Traces';
      case 'failures': return 'Failures';
      case 'report': return 'Executive Report';
      default: return 'Overview';
    }
  };

  return (
    <header className="topbar">
      <div className="crumb">
        <span>Workspace</span>
        <b>/</b>
        <strong>{formatTabName(activeTab)}</strong>
      </div>

      <div className="top-actions">
        <span className="saved">
          <span className="live-dot"></span>
          All systems operational
        </span>

        <button 
          className="icon-button" 
          data-testid="refresh-button" 
          title="Refresh evaluation state"
          onClick={() => window.location.reload()}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/>
            <path d="M21 3v5h-5"/>
            <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/>
            <path d="M8 16H3v5"/>
          </svg>
        </button>

        <button 
          className="report-button" 
          data-testid="open-report-button"
          onClick={onOpenReport}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>
            <path d="M14 2v4a2 2 0 0 0 2 2h4"/>
            <path d="M10 9H8"/>
            <path d="M16 13H8"/>
            <path d="M16 17H8"/>
          </svg>
          Executive report
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M7 7h10v10"/>
            <path d="M7 17 17 7"/>
          </svg>
        </button>

        <button 
          className="primary-button" 
          data-testid="run-evaluation-top-button"
          onClick={onRunEvaluation}
          disabled={isRunning}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="6 3 20 12 6 21 6 3"/>
          </svg>
          {isRunning ? 'Evaluating...' : 'Run evaluation'}
        </button>
      </div>
    </header>
  );
};
