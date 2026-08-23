import { useState, useEffect } from 'react';
import { Sidebar } from './components/Sidebar';
import { Topbar } from './components/Topbar';
import { OverviewView } from './components/OverviewView';
import { ScenariosView } from './components/ScenariosView';
import { TracesView } from './components/TracesView';
import { FailuresView } from './components/FailuresView';
import { ReportView } from './components/ReportView';
import './index.css';

type NavTab = 'overview' | 'scenarios' | 'traces' | 'failures' | 'report';

function App() {
  const [activeTab, setActiveTab] = useState<NavTab>('overview');
  const [data, setData] = useState<any>(null);
  const [runHistory, setRunHistory] = useState<any[]>([]);
  const [mode, setMode] = useState<'idle' | 'running' | 'finished'>('idle');
  const [error, setError] = useState<string | null>(null);
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [selectedScenarioId, setSelectedScenarioId] = useState<string>('SC-001');
  const [selectedRunId, setSelectedRunId] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/v1/scenarios')
      .then((res) => res.json())
      .then((resData) => {
        setScenarios(resData);
        if (resData && resData.length > 0) {
          setSelectedScenarioId(resData[0].scenario_id);
        }
      })
      .catch((err) => {
        console.error('Failed to fetch scenarios', err);
      });
  }, []);

  const runEvaluation = async (scenarioIdOverride?: string) => {
    const scId = scenarioIdOverride || selectedScenarioId || 'SC-001';
    setMode('running');
    setError(null);

    try {
      const res = await fetch('/api/v1/evaluations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario_id: scId })
      });
      if (!res.ok) {
        throw new Error(`API returned status ${res.status}`);
      }
      const json = await res.json();
      json.scenario_id = scId; // tag for UI
      json.run_id = `run-${Date.now()}`;
      setData(json);
      setRunHistory(prev => [json, ...prev]);
      setMode('finished');
    } catch (err: any) {
      console.error(err);
      setError(err.message || 'Failed to fetch evaluation data from API.');
      setMode('idle');
    }
  };

  const runCustomEvaluation = async (customData: any) => {
    setMode('running');
    setError(null);

    try {
      const res = await fetch('/api/v1/evaluations/custom', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(customData)
      });
      const json = await res.json();
      if (!res.ok) {
        throw new Error(json.detail || `API returned status ${res.status}`);
      }
      json.scenario_id = 'SC-CUSTOM'; // tag for UI
      json.run_id = `run-${Date.now()}`;
      setData(json);
      setRunHistory(prev => [json, ...prev]);
      setSelectedScenarioId('SC-CUSTOM');
      setMode('finished');
    } catch (err: any) {
      console.error(err);
      setError(err.message || 'Failed to run custom evaluation.');
      setMode('idle');
    }
  };

  const isRunning = mode === 'running';

  // Compute total blockers from the active baseline failure data (preserved across adaptive success)
  let failureCount = 0;
  if (data && data.baseline && data.baseline.failures) {
    failureCount = data.baseline.failures.length;
  } else if (data && data.baseline && data.baseline.evaluations) {
    failureCount = data.baseline.evaluations.filter((e: any) => e.outcome === 'FAIL').length;
  }

  return (
    <>
      {isRunning && (
        <div className="eval-loading-overlay">
          <div className="eval-loading-spinner" />
          <div className="eval-loading-text">
            <h3>Executing Evaluation Pipeline</h3>
            <p>Sandboxed agent execution in progress...</p>
          </div>
          <div className="eval-loading-stages">
            <div className="eval-loading-stage"><span className="stage-dot" />Orchestrating sandboxed execution</div>
            <div className="eval-loading-stage"><span className="stage-dot" />Extracting execution evidence</div>
            <div className="eval-loading-stage"><span className="stage-dot" />Running deterministic evaluators</div>
            <div className="eval-loading-stage"><span className="stage-dot" />Semantic LLM judge verification</div>
            <div className="eval-loading-stage"><span className="stage-dot" />Computing RELIQ reliability score</div>
          </div>
        </div>
      )}
    <div className="app-shell">
      {/* Sentinel Sidebar branded as RELIQ */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        failureCount={failureCount}
      />

      {/* Main Content Area with Topbar */}
      <main className="main">
        <Topbar
          activeTab={activeTab}
          onRunEvaluation={() => runEvaluation()}
          onOpenReport={() => setActiveTab('report')}
          isRunning={isRunning}
        />

        {error && (
          <div style={{
            background: '#3c2526',
            color: 'var(--red)',
            padding: '12px 42px',
            borderBottom: '1px solid var(--line)',
            fontSize: '12px',
            fontFamily: 'var(--font-mono)'
          }}>
            [EVALUATION ERROR] {error}
          </div>
        )}

        {/* View Router */}
        {activeTab === 'overview' && (
          <OverviewView
            evaluationData={data}
            runHistory={runHistory}
            onViewScenarios={() => setActiveTab('scenarios')}
            onViewBlockers={() => setActiveTab('failures')}
            onSelectScenarioTrace={(id, runId) => {
              setSelectedScenarioId(id);
              if (runId) setSelectedRunId(runId);
              setActiveTab('traces');
            }}
          />
        )}

        {activeTab === 'scenarios' && (
          <ScenariosView
            scenarios={scenarios}
            selectedScenarioId={selectedScenarioId}
            runHistory={runHistory}
            onSelectScenario={(id) => setSelectedScenarioId(id)}
            onRunControl={() => runEvaluation(selectedScenarioId)}
            onRunCustom={runCustomEvaluation}
            isRunning={isRunning}
          />
        )}

        {activeTab === 'traces' && (
          <TracesView
            evaluationData={data}
            runHistory={runHistory}
            selectedScenarioId={selectedScenarioId}
            selectedRunId={selectedRunId}
            onSelectRun={(id) => setSelectedRunId(id)}
          />
        )}

        {activeTab === 'failures' && (
          <FailuresView
            evaluationData={data}
            onInspectTrace={(id, runId) => {
              setSelectedScenarioId(id);
              if (runId) setSelectedRunId(runId);
              setActiveTab('traces');
            }}
          />
        )}

        {activeTab === 'report' && (
          <ReportView evaluationData={data} />
        )}
      </main>
    </div>
    </>
  );
}

export default App;
