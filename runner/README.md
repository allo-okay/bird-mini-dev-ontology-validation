# Published BIRD result and score runner

The current 62.40% result came from an Agent + Semantic run with Qwen4-Max, BIRD evidence, and Semantic fallback. This public repository includes sanitized question-level outcome categories and the official score outputs. It does not include generated SQL or the private service implementation.

## Verify the published run

From the repository root, run:

```sh
python runner/verify_published_run.py
python -m unittest discover -s tests -p 'test_published_run.py'
```

The verifier checks all 500 question IDs, primary outcome totals, fallback eligibility, combined match count, and both pinned upstream EX outputs. It does not regenerate SQL or independently rerun SQL against the database.

## Replay BIRD EX for another prediction file

Install the runner dependencies:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r runner/requirements.lock
```

Download `mini_dev_postgresql.jsonl` from the pinned dataset revision recorded in `runner/dataset.lock.json`. Restore the BIRD PostgreSQL snapshot separately, and configure a read-only database role through the environment:

```sh
export BIRD_PGHOST=127.0.0.1
export BIRD_PGPORT=5432
export BIRD_PGUSER=bird_reader
export BIRD_PGDATABASE=bird_mini_dev
# Supply BIRD_PGPASSWORD from a secret manager or protected environment.
python runner/score.py \
  --predictions /path/to/predict.json \
  --dataset-jsonl data/mini_dev_postgresql.jsonl \
  --output-log /tmp/bird-ex.txt
```

The scorer fetches the official evaluator at the exact revision recorded in `execution/evidence-enabled/summary.json`, verifies both source checksums, and uses the standard 30-second timeout. To independently replay the published 62.40% score, the corresponding generated predictions and database snapshot would also be required. They are not included in this sanitized publication package.

## Reproduce retrieval metrics

Follow the [retrieval report](../retrieval/README.md) to download the pinned questions and schema, install dependencies, and recompute the five model-free retrieval conditions from frozen candidate snapshots.
