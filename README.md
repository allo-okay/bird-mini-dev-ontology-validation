# BIRD Mini-Dev Qwen4-Max semantic retrieval comparison

This repository publishes two paired, full-set BIRD Mini-Dev PostgreSQL execution runs using Qwen4-Max:

| Condition | Execution accuracy (EX) | Accepted SQL | Input tokens | Output tokens | p50 latency | p95 latency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Schema-only baseline | 55.00% (275/500) | 496/500 | 1,280,114 | 73,084 | 2.563 s | 4.756 s |
| Two-hop Semantic hints | 56.20% (281/500) | 499/500 | 1,377,066 | 74,074 | 2.679 s | 4.637 s |

The observed paired-condition difference is +1.20 percentage points. This is one run per condition, not a statistical significance claim. The two-hop prompt adds frozen table and column retrieval hints from Freedo Semantic. Both conditions retain the complete BIRD PostgreSQL schema (including example values), use the same dataset revision and database snapshot, and are scored by the pinned upstream BIRD EX evaluator. No SQL repair or execution feedback was used during generation. Rejected or malformed SQL counts as incorrect.

## Files

Each condition directory contains:

- `predict.json`: all 500 predictions in BIRD order.
- `config.json`: model settings and input/retrieval fingerprints. It contains no API credential.
- `metrics.json`: execution score, token totals, latency percentiles, and database/dataset fingerprints.
- `eval_ex.txt`: output from the pinned upstream evaluator.
- `README.md`: method and replay instructions.

## Reproduction

The validation source and commands are maintained in [spatial-data-intelligent-validation](https://github.com/allo-okay/spatial-data-intelligent-validation). To reproduce generation, configure a Qwen API key in `QWEN_API_KEY` or a local ignored key file, then run the commands documented by the validation project. Never commit API keys. Re-scoring requires the pinned BIRD Mini-Dev PostgreSQL snapshot and the evaluator revision recorded in each `metrics.json`.

BIRD Mini-Dev source: [birdsql/bird_mini_dev](https://huggingface.co/datasets/birdsql/bird_mini_dev). The predictions and scores are benchmark-derived outputs; consult the dataset's license and terms before redistribution or reuse.
