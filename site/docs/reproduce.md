---
title: Reproduce the results
sidebar_position: 2
slug: /reproduce
---

<!-- Copyright (c) 2026 Freedo Tech. All rights reserved. -->

Clone the public repository and run the commands from its root.

```bash
git clone https://github.com/allo-okay/bird-mini-dev-ontology-validation.git
cd bird-mini-dev-ontology-validation
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r runner/requirements.lock
```

## Replay retrieval

Download the exact upstream PostgreSQL question file and schema using the [pinned input instructions](https://github.com/allo-okay/bird-mini-dev-ontology-validation/tree/main/runner#inputs). The runner verifies both checksums and scores the saved candidates locally.

```bash
for mode in baseline off one-hop two-hop shortest-path; do
  python runner/replay_retrieval.py \
    --dataset-jsonl data/mini_dev_postgresql.jsonl \
    --schema-json data/postgresql-schema.json \
    --snapshot "retrieval/replay/$mode.json"
done
```

## Replay execution

Restore the pinned BIRD PostgreSQL snapshot and configure the evaluator’s read-only database role. Use the [execution replay instructions](https://github.com/allo-okay/bird-mini-dev-ontology-validation/tree/main/runner#replay-official-execution-accuracy) to score both published prediction files. To reconstruct the generation prompts without calling a model, see the dry-run examples in the same guide.

The public release supports replay from frozen candidates. Generating the candidates again requires the original semantic service.
