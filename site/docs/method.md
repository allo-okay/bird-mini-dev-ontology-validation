---
title: Benchmark method
sidebar_position: 1
slug: /method
---

<!-- Copyright (c) 2026 Freedo Tech. All rights reserved. -->

The published results cover 500 BIRD Mini-Dev PostgreSQL questions. Three measurements answer different questions and have different inputs.

## Semantic layer definition and measured clauses

The platform's validation definition describes a semantic/ontology layer that grounds probabilistic model reasoning in explicit domain entities, relationships, and governed data, enabling deterministic retrieval, validation, and downstream execution. The current BIRD measurements test parts of this definition separately.

| Definition clause | Evidence here | Not measured here |
| --- | --- | --- |
| Ground model reasoning in entities and relationships | End-to-end result matches across model and query paths | Gold entity, property, and relationship-path resolution, hallucination rate, and attribution to retrieved Semantic context |
| Deterministic retrieval | Table and column candidate recall, precision, and complete coverage across five expansion modes | Object-record and graph-neighborhood retrieval, freshness, and whether the model uses each returned candidate correctly |
| Deterministic validation and downstream execution | SQL execution errors and row-set equality on a fixed PostgreSQL snapshot | Side-effecting action preconditions, idempotency, or downstream synchronization |
| Governed data | Read-only PostgreSQL benchmark role and a separate synthetic Flood mock check | Per-caller authorization and access-scope enforcement on approved real bindings |

Accordingly, 62.40% is an end-to-end execution result for this combined configuration. It is relevant to the definition's downstream execution clause, and it does not by itself validate the other clauses or isolate ontology contribution.

## Current full-stack execution

The primary condition used Agent-generated SQL with Semantic discovery and binding metadata. Qwen4-Max ran with thinking enabled at temperature zero. BIRD evidence was supplied where present in the question set, covering 365 questions. The evaluator kept reference SQL and rows outside the model context and applied the pinned BIRD PostgreSQL EX scorer with a 30-second query timeout.

The primary run matched 310/500 questions. A Semantic fallback was attempted only when the Agent prediction failed validation or execution. Ten fallback predictions were accepted for official replay. Two matched reference rows and eight returned a different result. The combined score is **312/500, or 62.40%**.

The result package contains question IDs and sanitized outcome classes. It omits question text, generated SQL, database rows, credentials, and platform source. `python runner/verify_published_run.py` verifies aggregate consistency and the included official evaluator output. This check validates the result package. It does not regenerate SQL or rerun the benchmark database.

## Model-profile pilot

Before the full run, one evidence-bearing question per database was evaluated for each path and profile. On the Semantic-generated SQL path, qwen-plus matched 1/11 and executed 5/11. Qwen4-Max with thinking enabled matched 4/11 and executed 8/11. The question set, evidence, route, and evaluator were held fixed. The pilot includes only 11 questions and changes both model profile and reasoning configuration, so it is an initial signal rather than a full-set estimate.

## Earlier SQL-path comparison

An earlier question-only run used qwen-plus on the same 500 questions with evidence off. Agent-generated SQL matched 28/500. Semantic-generated SQL matched 90/500. This is a 12.4 percentage-point difference between end-to-end query paths. Their prompts, context, guards, and repair behavior differed. It does not isolate an ontology-only effect.

## Model-free retrieval

The retrieval study called Semantic directly, without an Agent or an LLM. Reference tables and columns were derived from upstream SQL. Baseline, graph-off, one-hop, two-hop, and shortest-path candidate sets were compared using per-question mean recall and precision and complete coverage. One-hop table recall increased from 79.75% to 90.42%, while table precision decreased from 48.19% to 43.87%. These retrieval results do not show whether an Agent can use the additional context correctly.

## Attribution

The 62.40% score includes the selected model profile, evidence, Agent planning, Semantic discovery, and fallback. A controlled comparison is needed to estimate the separate model-profile and end-to-end route differences. A further paired comparison must hold the model, route, and context budget fixed while changing schema-derived context to expert-reviewed relationships to estimate ontology contribution.
