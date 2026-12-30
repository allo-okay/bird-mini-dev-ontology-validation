---
title: Verify and reproduce
sidebar_position: 2
slug: /reproduce
---

<!-- Copyright (c) 2026 Freedo Tech. All rights reserved. -->

Clone the public repository and run its result-package checks:

```bash
git clone https://github.com/allo-okay/bird-mini-dev-ontology-validation.git
cd bird-mini-dev-ontology-validation
python runner/verify_published_run.py
python -m unittest discover -s tests -p 'test_published_run.py'
```

The verifier checks 500 unique question IDs, primary outcome counts, fallback eligibility, the combined 312 correct results, and the included outputs from BIRD's pinned official EX evaluator. The published score is **62.40% (312/500)**.

This package includes sanitized outcome categories and official scorer outputs. Generated SQL and the full-stack Agent and Semantic implementation are not included, so these checks validate the published records without regenerating queries or independently rerunning PostgreSQL.

## Run the official scorer with another prediction file

To score a separate prediction file, download the pinned BIRD Mini-Dev PostgreSQL questions, restore the matching PostgreSQL database, and provide a read-only connection through environment variables. Install `runner/requirements.lock` first. Then follow the [score runner instructions](https://github.com/allo-okay/bird-mini-dev-ontology-validation/tree/main/runner#replay-bird-ex-for-another-prediction-file).

## Recompute retrieval metrics

The separate retrieval experiment can be recomputed from its frozen candidate snapshots using the [retrieval instructions](https://github.com/allo-okay/bird-mini-dev-ontology-validation/tree/main/retrieval).
