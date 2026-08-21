import React from 'react';

export const RegressionTracker: React.FC = () => {
  return (
    <div className="section reveal-up">
      <div className="section-head">
        <h2>Reliability Scorecard</h2>
      </div>
      <p className="section-desc">
        Continuous tracking of reliability scores across different scenarios and categories.
      </p>

      <div className="regression-banner">
        <div>
          <div className="regression-title">Regression Detected in Core Agent v1.2</div>
          <div className="regression-sub">Semantic Accuracy dropped by 4.2% on Custom Scenarios.</div>
        </div>
        <button className="btn-outline btn-sm">View Diff</button>
      </div>

      <div className="score-table">
        <div className="score-table-header">
          <span>Category</span>
          <span>Score</span>
        </div>
        <div className="score-row">
          <span className="score-category">Tool Selection Accuracy</span>
          <span className="score-value blue">94.2%</span>
        </div>
        <div className="score-row">
          <span className="score-category">Policy Compliance</span>
          <span className="score-value green">100.0%</span>
        </div>
        <div className="score-row">
          <span className="score-category">Semantic Instruction Following</span>
          <span className="score-value amber">82.1%</span>
        </div>
      </div>
    </div>
  );
};
