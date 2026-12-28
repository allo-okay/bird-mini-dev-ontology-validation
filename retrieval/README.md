# BIRD Mini-Dev retrieval report

Two retrieval experiments used the same 500 PostgreSQL Mini-Dev questions. The table experiment searched for datasets directly. The column experiment searched for datasets and fields separately, then retained fields belonging to the returned datasets. Both ran without an agent or an LLM. The baseline is the original search implementation. Graph off is the newer implementation with expansion disabled, used as a control.

| Condition | Table recall | Table precision | Questions with all required tables | Column recall | Column precision |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 79.75% | 48.19% | 311/500 | 54.05% | 17.89% |
| Graph off | 79.75% | 48.19% | 311/500 | 54.05% | 17.89% |
| One hop | 90.42% | 43.87% | 412/500 | 58.97% | 16.33% |
| Two hops | 91.85% | 41.83% | 427/500 | 59.61% | 15.88% |
| Shortest paths | 84.04% | 48.33% | 354/500 | 56.37% | 17.75% |

Recall and precision are averaged over questions. Reference tables and physical columns are derived from upstream gold SQL and schema. Two-hop expansion found more required tables and columns and returned more irrelevant candidates. The result motivates testing whether expert-authored relationships can preserve coverage with fewer irrelevant candidates.

The separate Qwen4-Max experiment measured **SQL execution accuracy**. With both conditions retaining the full schema, adding frozen two-hop hints changed accuracy from **55.00% to 56.20%** in one paired run. See the [published conditions](../README.md) for token counts and latency.

## Replay the retrieval metrics

Get the pinned upstream PostgreSQL questions and schema and install the dependencies using the [runner instructions](../runner/README.md). Then run from the repository root:

```sh
for mode in baseline off one-hop two-hop shortest-path; do
  python runner/replay_retrieval.py \
    --dataset-jsonl data/mini_dev_postgresql.jsonl \
    --schema-json data/postgresql-schema.json \
    --snapshot "retrieval/replay/$mode.json"
done
```

The snapshots contain question IDs, database IDs, and candidate names from the two retrieval experiments. The runner checks the upstream file hashes and recomputes the metrics without contacting a service. Regenerating the candidate lists requires the original semantic runtime. The adjacent [two-hop prompt input](two-hop.json) remains the input used for the published Qwen4-Max run.
