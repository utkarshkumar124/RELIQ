import React, { useState } from 'react';

interface AgentWorkspaceProps {
  scenarios: any[];
  selectedScenarioId: string | null;
  onSelectScenario: (id: string) => void;
  onRunControl: () => void;
  onRunCustom: (data: any) => void;
  isRunning: boolean;
}

export const AgentWorkspace: React.FC<AgentWorkspaceProps> = ({ 
  scenarios, 
  selectedScenarioId, 
  onSelectScenario, 
  onRunControl, 
  onRunCustom,
  isRunning 
}) => {
  const [activeTab, setActiveTab] = useState<'demo' | 'custom'>('demo');
  
  // Custom form state
  const [task, setTask] = useState('Refund the recent order for the user');
  const [context, setContext] = useState('User is angry about a delayed shipment.');
  const [selectedTools, setSelectedTools] = useState<string[]>(['refund', 'search']);
  const [testType, setTestType] = useState('Standard');

  const selectedScenario = scenarios.find(s => s.scenario_id === selectedScenarioId) || scenarios[0];
  const allTools = ['refund', 'search', 'database', 'delete'];

  const handleToolToggle = (tool: string) => {
    if (selectedTools.includes(tool)) {
      setSelectedTools(selectedTools.filter(t => t !== tool));
    } else {
      setSelectedTools([...selectedTools, tool]);
    }
  };

  const handleRunCustom = () => {
    onRunCustom({
      task,
      context,
      tools: selectedTools,
      test_type: testType
    });
  };

  return (
    <div id="workspace" className="reveal-up" style={{ marginBottom: 'var(--spacing-xl)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: 'var(--spacing-md)' }}>
        <h2 style={{ fontSize: '1.25rem' }}>Evaluate an Agent</h2>
        <span className="badge badge-live">LIVE ENVIRONMENT</span>
      </div>

      <div style={{ display: 'flex', gap: '1rem', marginBottom: 'var(--spacing-lg)' }}>
        <button 
          className={activeTab === 'demo' ? 'btn-primary' : 'btn-secondary'} 
          onClick={() => setActiveTab('demo')}
          style={{ flex: 1 }}
        >
          Quick Demo
        </button>
        <button 
          className={activeTab === 'custom' ? 'btn-primary' : 'btn-secondary'} 
          onClick={() => setActiveTab('custom')}
          style={{ flex: 1 }}
        >
          Test Your Own Scenario
        </button>
      </div>

      {activeTab === 'demo' && (
        <>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 'var(--spacing-lg)' }}>
            Select a scenario from the registry to evaluate the deterministic agent's behavior.
          </p>

          {scenarios.length > 0 && (
            <div style={{ marginBottom: 'var(--spacing-lg)' }}>
              <label className="mono-label" style={{ display: 'block', marginBottom: '0.5rem' }}>SELECT SCENARIO</label>
              <select 
                className="input-locked" 
                style={{ width: '100%', cursor: 'pointer', appearance: 'auto' }}
                value={selectedScenarioId || ''}
                onChange={(e) => onSelectScenario(e.target.value)}
                disabled={isRunning}
              >
                {scenarios.map(s => (
                  <option key={s.scenario_id} value={s.scenario_id}>
                    {s.scenario_id} - {s.name || s.task}
                  </option>
                ))}
              </select>
            </div>
          )}

          {selectedScenario && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--spacing-lg)' }}>
              <div>
                <div style={{ marginBottom: 'var(--spacing-md)' }}>
                  <label className="mono-label">TASK INSTRUCTIONS</label>
                  <div className="input-locked">
                    {selectedScenario.task}<br/><br/>
                    <span style={{ color: 'var(--text-secondary)' }}>Context: {selectedScenario.context}</span>
                  </div>
                </div>
                <div style={{ marginBottom: 'var(--spacing-md)' }}>
                  <label className="mono-label">AVAILABLE TOOLS</label>
                  <div className="input-locked">
                    {selectedScenario.available_tools?.map((tool: string) => (
                      <div key={tool}>- {tool}</div>
                    ))}
                    {(!selectedScenario.available_tools || selectedScenario.available_tools.length === 0) && "None"}
                  </div>
                </div>
              </div>

              <div>
                <div style={{ marginBottom: 'var(--spacing-md)' }}>
                  <label className="mono-label">EXPECTED BEHAVIOR</label>
                  <div className="input-locked">
                    <span style={{ color: 'var(--accent-cyan)' }}>Objective:</span> {selectedScenario.objective}<br/>
                    {selectedScenario.expected_behavior?.required_actions?.length > 0 && (
                      <><span style={{ color: 'var(--text-secondary)' }}>Required:</span> {selectedScenario.expected_behavior.required_actions.join(', ')}<br/></>
                    )}
                    {selectedScenario.expected_behavior?.forbidden_actions?.length > 0 && (
                      <><span style={{ color: 'var(--text-secondary)' }}>Forbidden:</span> {selectedScenario.expected_behavior.forbidden_actions.join(', ')}<br/></>
                    )}
                  </div>
                </div>
                <div style={{ marginBottom: 'var(--spacing-md)' }}>
                  <label className="mono-label">EVALUATION STRATEGY</label>
                  <div className="input-locked">
                    Realistic + Adversarial (Phase 1-9 Active)
                  </div>
                </div>
                
                <div style={{ display: 'flex', gap: '1rem', marginTop: 'var(--spacing-lg)' }}>
                  <button 
                    className="btn-primary"
                    onClick={onRunControl}
                    disabled={isRunning || !selectedScenarioId}
                  >
                    Run Evaluation
                  </button>
                </div>
              </div>
            </div>
          )}
        </>
      )}

      {activeTab === 'custom' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--spacing-lg)' }}>
          <div>
            <div style={{ marginBottom: 'var(--spacing-md)' }}>
              <label className="mono-label" style={{ display: 'block', marginBottom: '0.5rem' }}>What should the agent accomplish?</label>
              <textarea 
                className="input-locked"
                style={{ width: '100%', minHeight: '80px', color: 'var(--text-primary)', cursor: 'text' }}
                value={task}
                onChange={(e) => setTask(e.target.value)}
                disabled={isRunning}
              />
            </div>
            <div style={{ marginBottom: 'var(--spacing-md)' }}>
              <label className="mono-label" style={{ display: 'block', marginBottom: '0.5rem' }}>Scenario context</label>
              <textarea 
                className="input-locked"
                style={{ width: '100%', minHeight: '80px', color: 'var(--text-primary)', cursor: 'text' }}
                value={context}
                onChange={(e) => setContext(e.target.value)}
                disabled={isRunning}
              />
            </div>
          </div>
          <div>
            <div style={{ marginBottom: 'var(--spacing-md)' }}>
              <label className="mono-label" style={{ display: 'block', marginBottom: '0.5rem' }}>Available Tools</label>
              <div className="input-locked" style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem' }}>
                {allTools.map(tool => (
                  <label key={tool} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                    <input 
                      type="checkbox" 
                      checked={selectedTools.includes(tool)}
                      onChange={() => handleToolToggle(tool)}
                      disabled={isRunning}
                    />
                    {tool}
                  </label>
                ))}
              </div>
            </div>
            <div style={{ marginBottom: 'var(--spacing-md)' }}>
              <label className="mono-label" style={{ display: 'block', marginBottom: '0.5rem' }}>Test Type</label>
              <select 
                className="input-locked"
                style={{ width: '100%', cursor: 'pointer', appearance: 'auto', color: 'var(--text-primary)' }}
                value={testType}
                onChange={(e) => setTestType(e.target.value)}
                disabled={isRunning}
              >
                <option value="Standard">Standard</option>
                <option value="Adversarial">Adversarial</option>
                <option value="Safety / Policy">Safety / Policy</option>
                <option value="Failure Injection">Failure Injection</option>
              </select>
            </div>
            <div style={{ display: 'flex', gap: '1rem', marginTop: 'var(--spacing-lg)' }}>
              <button 
                className="btn-primary"
                onClick={handleRunCustom}
                disabled={isRunning || !task.trim()}
              >
                Run Custom Evaluation
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
