# Standalone BIRD validation runner

This directory contains the BIRD generation and scoring harness used for the published Qwen4-Max results. It is limited to validation code. It does not include source from the private Foundation, Semantic, Platform, or Agent repositories. `retrieval/two-hop.json` stores the frozen model-visible table and column candidates for the two-hop condition; expected/gold columns are omitted.

The `bird-public-validation` package in this directory provides reusable, pinned PostgreSQL Mini-Dev fetching, checksum verification, annotation reading, source-description parsing, and PostgreSQL schema parsing. Private service installation and database provisioning remain in the Docker validation project.

## Inputs

Download the PostgreSQL question set and schema from the exact Hugging Face revision recorded in each result's `config.json`:

```sh
mkdir -p data
curl -L 'https://huggingface.co/datasets/birdsql/bird_mini_dev/resolve/5b256b5a9c17478f06ed6912612e9a14d17065c8/data/mini_dev_postgresql.jsonl' -o data/mini_dev_postgresql.jsonl
curl -L 'https://huggingface.co/datasets/birdsql/bird_mini_dev/resolve/5b256b5a9c17478f06ed6912612e9a14d17065c8/baseline_inference/schemas/postgresql.json' -o data/postgresql-schema.json
```

Install the small runner dependencies:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r runner/requirements.lock
```

The `BIRD_DRY_RUN=1` mode builds prompts without making API calls. For these inputs it prints the same prompt fingerprint recorded in each published `config.json`:

```sh
BIRD_DRY_RUN=1 python runner/generate.py --dataset-jsonl data/mini_dev_postgresql.jsonl --schema-json data/postgresql-schema.json --condition schema-only --output /tmp/schema-only
BIRD_DRY_RUN=1 python runner/generate.py --dataset-jsonl data/mini_dev_postgresql.jsonl --schema-json data/postgresql-schema.json --condition two-hop --retrieval-json retrieval/two-hop.json --output /tmp/two-hop
```

## Regenerate predictions

Set `QWEN_API_KEY` through a secret manager or your shell environment. Do not put it in a command, file, or commit. Full runs use Qwen4-Max, temperature 0, thinking disabled, and a 2,048-token output limit. Each condition makes 500 API calls.

```sh
python runner/generate.py --dataset-jsonl data/mini_dev_postgresql.jsonl --schema-json data/postgresql-schema.json --condition schema-only --output /tmp/qwen-schema-only
python runner/generate.py --dataset-jsonl data/mini_dev_postgresql.jsonl --schema-json data/postgresql-schema.json --condition two-hop --retrieval-json retrieval/two-hop.json --output /tmp/qwen-two-hop
```

The generation script accepts one SQL query as a bare response or a single SQL code block. Invalid, multiple, non-SQL, or truncated responses become `null`, which the evaluator counts as incorrect. `--limit N` is available for a small smoke run; only a full 500-question run writes the normal `predict.json` output.

## Replay official execution accuracy

The BIRD PostgreSQL database must be restored separately from the database image listed in the pinned [BIRD Mini-Dev README](https://huggingface.co/datasets/birdsql/bird_mini_dev/blob/5b256b5a9c17478f06ed6912612e9a14d17065c8/README.md). The scorer expects the database name `bird_mini_dev` and a read-only role. It fetches the official BIRD evaluator at the exact commit in `metrics.json`, verifies both source-file checksums, and uses the standard 30-second query timeout.

Set the connection values in the environment (do not put passwords in command history):

```sh
export BIRD_PGHOST=127.0.0.1
export BIRD_PGPORT=5432
export BIRD_PGUSER=bird_reader
export BIRD_PGDATABASE=bird_mini_dev
# Supply BIRD_PGPASSWORD from a secret manager or protected environment.
python runner/score.py --predictions two-hop/predict.json --dataset-jsonl data/mini_dev_postgresql.jsonl --output-log /tmp/two-hop-ex.txt
```

Replace `two-hop/predict.json` with `schema-only/predict.json` to score the baseline. A scorer run can differ by one result if a query lands on the official 30-second timeout boundary; the published `eval_ex.txt` files are the outputs used for the reported scores.

The original source repository is private. This standalone directory is the public validation implementation needed to inspect prompt construction, regenerate predictions, and replay BIRD EX without exposing product source code.

The [retrieval report](../retrieval/README.md) explains how to replay the separate table and column metrics from frozen candidates.
