// Copyright (c) 2026 Freedo Tech. All rights reserved.

import React, {useState} from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import evidenceEnabled from '../../../execution/evidence-enabled/summary.json';

const repo = 'https://github.com/allo-okay/bird-mini-dev-ontology-validation';
const conditions = [
  {name: 'Baseline', table: [79.75, 48.19, 62.2], column: [54.05, 17.89, 17.2]},
  {name: 'Graph off', table: [79.75, 48.19, 62.2], column: [54.05, 17.89, 17.2]},
  {name: 'One hop', table: [90.42, 43.87, 82.4], column: [58.97, 16.33, 21.6]},
  {name: 'Two hops', table: [91.85, 41.83, 85.4], column: [59.61, 15.88, 22.6]},
  {name: 'Shortest paths', table: [84.04, 48.33, 70.8], column: [56.37, 17.75, 19.8]},
];
const metrics = [
  ['Recall', 'Average share of required candidates found'],
  ['Precision', 'Average share of returned candidates that were required'],
  ['Complete coverage', 'Share of questions with every required candidate found'],
];

function RetrievalChart() {
  const [kind, setKind] = useState('table');
  const [metric, setMetric] = useState(0);
  return (
    <section id="retrieval" className="chapter">
      <div className="chapter-heading">
        <div><p className="eyebrow">02 / Retrieval</p><h2>What did the graph find?</h2></div>
        <p>Five search conditions on the same 500 questions. More expansion found more required candidates and lowered precision.</p>
      </div>
      <div className="chart-panel">
        <div className="chart-controls">
          <div className="segment" role="group" aria-label="Candidate type">
            {['table', 'column'].map(value => (
              <button key={value} type="button" aria-pressed={kind === value} onClick={() => setKind(value)}>
                {value === 'table' ? 'Tables' : 'Columns'}
              </button>
            ))}
          </div>
          <label className="metric-select">Metric
            <select value={metric} onChange={event => setMetric(Number(event.target.value))}>
              {metrics.map(([label], index) => <option key={label} value={index}>{label}</option>)}
            </select>
          </label>
        </div>
        <p className="chart-caption" aria-live="polite">{kind === 'table' ? 'Tables' : 'Columns'} · {metrics[metric][1]}</p>
        <div className="bar-chart" role="group" aria-label={metrics[metric][0] + ' by graph condition'}>
          {conditions.map(condition => {
            const value = condition[kind][metric];
            return (
              <div key={condition.name} className={'chart-row' + (condition.name === 'One hop' ? ' highlight' : '')}>
                <span>{condition.name}</span>
                <span className="bar-track" aria-hidden="true"><span style={{width: value + '%'}} /></span>
                <output>{value.toFixed(2)}%</output>
              </div>
            );
          })}
        </div>
        <div className="chart-footer">
          <Link to="/docs/method/">Read the methodology →</Link>
          <a href={repo + '/tree/main/retrieval/replay'}>Download candidate snapshots ↗</a>
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  const artwork = useBaseUrl('/img/benchmark-flat.webp');
  const primary = evidenceEnabled.primary;
  const combined = evidenceEnabled.fallback;
  return (
    <Layout title="BIRD Mini-Dev Semantic Validation" description="Current Freedo Agent and Semantic validation on 500 BIRD Mini-Dev PostgreSQL questions.">
      <main className="benchmark">
        <section className="hero-panel">
          <div className="hero-copy">
            <p className="eyebrow">BIRD MINI-DEV / POSTGRESQL</p>
            <h1><span>From semantic context</span>{' '}<span>to correct SQL</span></h1>
            <p>Freedo Agent + Semantic scored {combined.combined_ex_percent.toFixed(2)}% ({combined.combined_matched}/500) with Qwen4-Max, BIRD evidence, and Semantic fallback.</p>
            <div className="hero-actions">
              <a className="cta" href="#execution">See the current result <span aria-hidden="true">↓</span></a>
              <Link className="secondary" to="/docs/reproduce/">Verify the published summary ↗</Link>
            </div>
          </div>
          <img className="hero-art" src={artwork} alt="" fetchPriority="high" width="1536" height="1024" />
        </section>
        <dl className="metric-strip">
          <div><dt>Current execution accuracy</dt><dd>{combined.combined_ex_percent.toFixed(2)}<span>%</span></dd></div>
          <div><dt>Correct results</dt><dd>{combined.combined_matched}<span> / 500</span></dd></div>
          <div><dt>One-hop table recall</dt><dd>90.42<span>%</span></dd></div>
        </dl>
        <section className="chapter execution" id="execution">
          <div className="chapter-heading">
            <div><p className="eyebrow">01 / Current full-stack run</p><h2>62.40% on the complete question set</h2></div>
            <p>The primary Agent run matched 310 questions. Semantic fallback recovered two more from the 25 validation or execution failures.</p>
          </div>
          <div className="execution-panel">
            <div><span>Agent SQL with Semantic discovery</span><strong>{primary.ex_percent.toFixed(2)}%</strong><small>{primary.matched} / 500 matched</small></div>
            <div><span>Combined with Semantic fallback</span><strong>{combined.combined_ex_percent.toFixed(2)}%</strong><small>{combined.combined_matched} / 500 matched</small></div>
            <div><span>Fallback gain</span><strong>+{(combined.combined_ex_percent - primary.ex_percent).toFixed(2)} pp</strong><small>{combined.matched} additional exact row-set matches</small></div>
          </div>
          <p className="execution-note">Fallback was attempted only after validation or execution failure. It produced 10 predictions for official replay, with two matching the reference. <a href={repo + '/tree/main/execution/evidence-enabled'}>Inspect sanitized outcomes ↗</a></p>
          <p className="execution-note">The score combines model selection, evidence, Agent and Semantic behavior, and fallback. The direct retrieval study below isolates search metrics and does not establish the causal contribution of ontology quality.</p>
        </section>
        <RetrievalChart />
      </main>
    </Layout>
  );
}
