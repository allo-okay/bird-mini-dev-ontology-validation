// Copyright (c) 2026 Freedo Tech. All rights reserved.

import React, {useState} from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import baseline from '../../../schema-only/metrics.json';
import twoHop from '../../../two-hop/metrics.json';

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
        <div><p className="eyebrow">01 / Retrieval</p><h2>What did the graph find?</h2></div>
        <p>Five search conditions on the same 500 questions. Two hops found the most required candidates and lowered precision.</p>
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
              <div key={condition.name} className={'chart-row' + (condition.name === 'Two hops' ? ' highlight' : '')}>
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
  const darkArtwork = useBaseUrl('/img/retrieval-graph.jpg');
  const lightArtwork = useBaseUrl('/img/retrieval-graph-light.svg');
  return (
    <Layout title="Ontology retrieval benchmark" description="Explore and reproduce table and column retrieval and text-to-SQL results on 500 BIRD Mini-Dev questions.">
      <main className="benchmark">
        <section className="hero-panel">
          <img className="hero-dark-art" src={darkArtwork} alt="" fetchPriority="high" width="1800" height="1013" />
          <img className="hero-light-art" src={lightArtwork} alt="" fetchPriority="high" width="1800" height="1013" />
          <div className="hero-copy">
            <p className="eyebrow">BIRD MINI-DEV / POSTGRESQL</p>
            <h1><span>Measuring</span>{' '}<span>ontology retrieval</span></h1>
            <p>From finding the right tables and columns to executing the right SQL. A paired benchmark on 500 questions.</p>
            <div className="hero-actions">
              <a className="cta" href="#retrieval">Explore results <span aria-hidden="true">↓</span></a>
              <Link className="secondary" to="/docs/reproduce/">Reproduce the run ↗</Link>
            </div>
          </div>
        </section>
        <dl className="metric-strip">
          <div><dt>Questions scored</dt><dd>500</dd></div>
          <div><dt>Two-hop table recall</dt><dd>91.85<span>%</span></dd></div>
          <div><dt>Two-hop SQL accuracy</dt><dd>{twoHop.ex_percent.toFixed(2)}<span>%</span></dd></div>
        </dl>
        <RetrievalChart />
        <section className="chapter execution" id="execution">
          <div className="chapter-heading">
            <div><p className="eyebrow">02 / SQL execution</p><h2>From candidates to correct SQL</h2></div>
            <p>Qwen4-Max received the full schema in both conditions. The second run also received frozen two-hop candidates.</p>
          </div>
          <div className="execution-panel">
            <div><span>Schema only</span><strong>{baseline.ex_percent.toFixed(2)}%</strong><small>275 / 500 correct</small></div>
            <div><span>Schema + two-hop candidates</span><strong>{twoHop.ex_percent.toFixed(2)}%</strong><small>281 / 500 correct</small></div>
            <div><span>Observed difference</span><strong>+{(twoHop.ex_percent - baseline.ex_percent).toFixed(2)} pp</strong><small>One run per condition</small></div>
          </div>
          <p className="execution-note">Execution accuracy compares SQL results with the reference query on the same database snapshot. <a href={repo + '#readme'}>See tokens, latency, and prediction files ↗</a></p>
        </section>
      </main>
    </Layout>
  );
}
