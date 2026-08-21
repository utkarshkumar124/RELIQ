import React, { useState, useRef, useEffect } from 'react';

interface SidebarProps {
  activeTab: 'overview' | 'scenarios' | 'traces' | 'failures' | 'report';
  setActiveTab: (tab: 'overview' | 'scenarios' | 'traces' | 'failures' | 'report') => void;
  failureCount: number;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab, failureCount }) => {
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const userMenuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (userMenuRef.current && !userMenuRef.current.contains(event.target as Node)) {
        setUserMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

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
      <div className="workspace-switch" data-testid="workspace-switch">
        <span className="live-dot"></span>
        <span>Acme Support · Production Gate</span>
        <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="m6 9 6 6 6-6"/>
        </svg>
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

      {/* Sidebar Footer */}
      <div className="side-bottom">
        <div className="agent-mini">
          <div className="bot-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 8V4H8"/>
              <rect width="16" height="12" x="4" y="8" rx="2"/>
              <path d="M2 14h2"/>
              <path d="M20 14h2"/>
              <path d="M15 13v2"/>
              <path d="M9 13v2"/>
            </svg>
          </div>
          <div>
            <small>ACTIVE AGENT</small>
            <strong>Refund Concierge</strong>
            <span>v1.4.2 · production</span>
          </div>
        </div>

        <button className="side-link" data-testid="settings-button">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M14 17H5"/>
            <path d="M19 7h-9"/>
            <circle cx="17" cy="17" r="3"/>
            <circle cx="7" cy="7" r="3"/>
          </svg>
          Workspace settings
        </button>

        <div className="user-section" ref={userMenuRef}>
          <button 
            className={`user ${userMenuOpen ? 'active' : ''}`}
            onClick={() => setUserMenuOpen(!userMenuOpen)}
          >
            <div className="avatar">JD</div>
            <div className="user-details">
              <strong>Jordan Davis</strong>
              <span>Evaluation Judge</span>
            </div>
            <svg 
              className={`dropdown-icon ${userMenuOpen ? 'open' : ''}`}
              xmlns="http://www.w3.org/2000/svg" 
              width="14" height="14" 
              viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
            >
              <path d="m6 9 6 6 6-6"/>
            </svg>
          </button>
          
          {userMenuOpen && (
            <div className="user-dropdown">
              <button className="dropdown-item">Profile & Preferences</button>
              <button className="dropdown-item">Team Members</button>
              <button className="dropdown-item">API Keys</button>
              <div className="dropdown-divider"></div>
              <button className="dropdown-item danger">Sign Out</button>
            </div>
          )}
        </div>
      </div>
    </aside>
  );
};
