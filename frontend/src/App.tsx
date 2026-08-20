import { useState, useEffect } from 'react'
import { HeroSection } from './components/HeroSection'
import { AgentWorkspace } from './components/AgentWorkspace'
import { ScenarioGeneration } from './components/ScenarioGeneration'
import { LivePipeline } from './components/LivePipeline'
import { GuardrailTester } from './components/GuardrailTester'
import { RegressionTracker } from './components/RegressionTracker'
import { LiveExecutionState } from './components/LiveExecutionState'
import { ExecutionDetails } from './components/ExecutionDetails'
import './index.css'

function App() {
  const [data, setData] = useState<any>(null);
  const [mode, setMode] = useState<'idle' | 'running' | 'finished'>('idle');
  const [error, setError] = useState<string | null>(null);
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [selectedScenarioId, setSelectedScenarioId] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/v1/scenarios')
      .then(res => res.json())
      .then(data => {
        setScenarios(data);
        if (data && data.length > 0) {
          setSelectedScenarioId(data[0].scenario_id);
        }
      })
      .catch(err => {
        console.error("Failed to fetch scenarios", err);
      });
  }, []);

  const runEvaluation = async () => {
    if (!selectedScenarioId) return;
    
    setMode('running');
    setError(null);
    setData(null);
    
    try {
      const res = await fetch('/api/v1/evaluations', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ scenario_id: selectedScenarioId })
      });
      if (!res.ok) {
        throw new Error(`API returned status ${res.status}`);
      }
      const json = await res.json();
      
      setData(json);
      setMode('finished');
      
      // Scroll to architecture view automatically when data loads
      setTimeout(() => {
        document.getElementById('architecture')?.scrollIntoView({ behavior: 'smooth' });
      }, 100);

    } catch (err: any) {
      console.error(err);
      setError(err.message || 'Failed to fetch evaluation data from API.');
      setMode('idle');
    }
  };

  const runCustomEvaluation = async (customData: any) => {
    setMode('running');
    setError(null);
    setData(null);
    
    try {
      const res = await fetch('/api/v1/evaluations/custom', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(customData)
      });
      
      const json = await res.json();
      
      if (!res.ok) {
        throw new Error(json.detail || `API returned status ${res.status}`);
      }
      
      setData(json);
      setMode('finished');
      
      setTimeout(() => {
        document.getElementById('architecture')?.scrollIntoView({ behavior: 'smooth' });
      }, 100);

    } catch (err: any) {
      console.error(err);
      setError(err.message || 'Failed to run custom evaluation.');
      setMode('idle');
    }
  };

  const isRunning = mode === 'running';

  return (
    <div className="container">
      <HeroSection />
      
      <AgentWorkspace 
        scenarios={scenarios}
        selectedScenarioId={selectedScenarioId}
        onSelectScenario={setSelectedScenarioId}
        onRunControl={runEvaluation} 
        onRunCustom={runCustomEvaluation}
        isRunning={isRunning} 
      />
      
      <ScenarioGeneration />

      {error && (
        <div style={{ color: 'var(--accent-fail)', fontFamily: 'var(--font-mono)', fontSize: '0.85rem', marginTop: 'var(--spacing-md)' }}>
          [ERROR] {error}
        </div>
      )}

      {isRunning && <LiveExecutionState />}

      {data && mode === 'finished' && (
        <>
          <LivePipeline data={data} mode="negative" />
          <ExecutionDetails data={data} />
        </>
      )}

      <GuardrailTester />
      <RegressionTracker />

    </div>
  )
}

export default App
