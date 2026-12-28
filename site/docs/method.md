---
title: Benchmark method
sidebar_position: 1
slug: /method
---

<!-- Copyright (c) 2026 Freedo Tech. All rights reserved. -->

The benchmark covers the full BIRD Mini-Dev PostgreSQL split, with 500 natural-language questions across 11 databases.

## Retrieval

The table experiment ran a dataset search for each question. The column experiment searched datasets and fields separately and kept the fields belonging to returned tables. The reference table and column names were derived from the upstream gold SQL and schema. The retrieval runs used neither a model nor an agent.

- **Recall** measures the fraction of required candidates found.
- **Precision** measures the fraction of returned candidates that were required.
- **Complete coverage** measures the fraction of questions with every required candidate found.

Baseline is the original search. Graph off uses the new implementation with expansion disabled. Its candidate metrics match the baseline. One hop, two hops, and shortest paths measure three expansion strategies. See the [complete results and snapshots](https://github.com/allo-okay/bird-mini-dev-ontology-validation/tree/main/retrieval).

## SQL execution

Both conditions gave Qwen4-Max the full schema. One added frozen two-hop table and column hints. The pinned BIRD evaluator compared each prediction’s execution result against the reference on the same PostgreSQL snapshot. Rejected responses counted as incorrect. The observed 1.20 percentage point increase comes from one paired run.

[Prediction files, token counts, and latency](https://github.com/allo-okay/bird-mini-dev-ontology-validation#readme)
