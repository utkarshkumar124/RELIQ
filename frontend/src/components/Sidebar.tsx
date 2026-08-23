import React, { useState, useRef, useEffect } from 'react';

interface SidebarProps {
  activeTab: 'overview' | 'scenarios' | 'traces' | 'failures' | 'report';
  setActiveTab: (tab: 'overview' | 'scenarios' | 'traces' | 'failures' | 'report') => void;
  failureCount: number;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab, failureCount }) => {
  const [workspaceMenuOpen, setWorkspaceMenuOpen] = useState(false);
  const [activeWorkspace, setActiveWorkspace] = useState('Acme Support · Production Gate');
  const workspaceMenuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (workspaceMenuRef.current && !workspaceMenuRef.current.contains(event.target as Node)) {
        setWorkspaceMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const workspaces = [
    'Acme Support · Production Gate',
    'Checkout Service · Staging Sandbox',
    'Billing Operations · Testbed'
  ];

  return (
    <aside className="sidebar">
      {/* Brand Identity */}
      <div className="brand">
        <div className="brand-mark">
          <span>+</span>
        </div>
        <div>
          <b>RELIQ</b>
          <small>AGENT RELIABILITY</small>
        </div>
      </div>

      {/* Workspace Switcher */}
      <div className="workspace-container" ref={workspaceMenuRef}>
        <button 
          className={`workspace-switch ${workspaceMenuOpen ? 'active' : ''}`}
          data-testid="workspace-switch"
          onClick={() => setWorkspaceMenuOpen(!workspaceMenuOpen)}
          type="button"
        >
          <span className="live-dot"></span>
          <span className="workspace-name">{activeWorkspace}</span>
          <svg 
            className={`dropdown-icon ${workspaceMenuOpen ? 'open' : ''}`}
            xmlns="http://www.w3.org/2000/svg" 
            width="13" height="13" 
            viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
          >
            <path d="m6 9 6 6 6-6"/>
          </svg>
        </button>

        {workspaceMenuOpen && (
          <div className="workspace-dropdown">
            <div className="dropdown-label">WORKSPACES</div>
            {workspaces.map((ws) => (
              <button
                key={ws}
                className={`dropdown-item ${activeWorkspace === ws ? 'selected' : ''}`}
                onClick={() => {
                  setActiveWorkspace(ws);
                  setWorkspaceMenuOpen(false);
                }}
              >
                <span className="live-dot"></span>
                <span>{ws}</span>
                {activeWorkspace === ws && (
                  <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="var(--cyan)" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginLeft: 'auto' }}>
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                )}
              </button>
            ))}
            <div className="dropdown-divider"></div>
            <button className="dropdown-item" onClick={() => setWorkspaceMenuOpen(false)} style={{ color: 'var(--cyan)' }}>
              + Create new workspace
            </button>
          </div>
        )}
      </div>

      {/* Navigation */}
      <nav className="side-nav">
        <button
          data-testid="nav-overview"
          className={activeTab === 'overview' ? 'active' : ''}
          onClick={() => setActiveTab('overview')}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="m12 14 4-4"/>
            <path d="M3.34 19a10 10 0 1 1 17.32 0"/>
          </svg>
          Overview
        </button>

        <button
          data-testid="nav-scenarios"
          className={activeTab === 'scenarios' ? 'active' : ''}
          onClick={() => setActiveTab('scenarios')}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/>
            <path d="M6.453 15h11.094"/>
            <path d="M8.5 2h7"/>
          </svg>
          Scenarios
        </button>

        <button
          data-testid="nav-traces"
          className={activeTab === 'traces' ? 'active' : ''}
          onClick={() => setActiveTab('traces')}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>
          </svg>
          Traces
        </button>

        <button
          data-testid="nav-failures"
          className={activeTab === 'failures' ? 'active' : ''}
          onClick={() => setActiveTab('failures')}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>
            <path d="M12 8v4"/>
            <path d="M12 16h.01"/>
          </svg>
          Failures
          {failureCount > 0 && <em>{failureCount}</em>}
        </button>

        <button
          data-testid="nav-report"
          className={activeTab === 'report' ? 'active' : ''}
          onClick={() => setActiveTab('report')}
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>
            <path d="M14 2v4a2 2 0 0 0 2 2h4"/>
            <path d="M10 9H8"/>
            <path d="M16 13H8"/>
            <path d="M16 17H8"/>
          </svg>
          Report
        </button>
      </nav>

    </aside>
  );
};
