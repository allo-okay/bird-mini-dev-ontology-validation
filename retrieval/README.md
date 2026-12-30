# BIRD Mini-Dev retrieval results

The retrieval experiment ran against the same 500 PostgreSQL Mini-Dev questions without an Agent or an LLM. Table search queried datasets directly. Column search queried datasets and fields separately, then kept fields belonging to returned datasets. Reference tables and columns came from the upstream SQL and schema.

| Condition | Table recall | Table precision | All required tables | Column recall | Column precision | All required columns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 79.75% | 48.19% | 311/500 | 54.05% | 17.89% | 86/500 |
| Graph off | 79.75% | 48.19% | 311/500 | 54.05% | 17.89% | 86/500 |
| One hop | 90.42% | 43.87% | 412/500 | 58.97% | 16.33% | 108/500 |
| Two hops | 91.85% | 41.83% | 427/500 | 59.61% | 15.88% | 113/500 |
| Shortest paths | 84.04% | 48.33% | 354/500 | 56.37% | 17.75% | 99/500 |

Recall and precision are averaged over questions. Expansion improved coverage and recall while reducing table and column precision. This experiment measures retrieval only. It does not determine whether a model uses the returned context correctly. The separate [current execution result](../execution/evidence-enabled/summary.json) measures the combined Agent + Semantic path with Qwen4-Max and evidence.

## Replay retrieval metrics

Get the pinned upstream PostgreSQL questions and schema and install dependencies using the [runner instructions](../runner/README.md). Run from the repository root:

```sh
for mode in baseline off one-hop two-hop shortest-path; do
  python runner/replay_retrieval.py \
    --dataset-jsonl data/mini_dev_postgresql.jsonl \
    --schema-json data/postgresql-schema.json \
    --snapshot "retrieval/replay/$mode.json"
done
```

The snapshots contain question IDs, database IDs, and candidate names. The runner verifies upstream input hashes and recomputes the metrics without contacting a service. Regenerating the candidate lists requires the Semantic runtime.
