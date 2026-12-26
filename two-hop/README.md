# BIRD Mini-Dev 2026 — qwen4-max / two-hop

PostgreSQL execution accuracy: **56.20%** on all 500 questions
from [BIRD Mini-Dev](https://huggingface.co/datasets/birdsql/bird_mini_dev/tree/5b256b5a9c17478f06ed6912612e9a14d17065c8)
(CC BY-SA 4.0). PostgreSQL only; one run. See [official EX output](eval_ex.txt).

## Method

We supplied the full upstream PostgreSQL schema (including examples) and
two-hop retrieval hints from the Freedo Semantic service. Each database's ontology
was generated from table definitions, keys and column descriptions. We replayed frozen
question-only MCP searches (up to eight tables, plus matches from the top 30 fields
restricted to retrieved tables). Neither ranking nor prompt construction used gold SQL.

The model received one fresh prompt per question with the supplied BIRD evidence. Qwen OpenAI-compatible API, model qwen4-max; temperature 0, thinking disabled, maximum generated tokens 2048.
No SQL repair, selection among candidates, or access to execution results during generation.
We accepted bare SQL or one SQL code fence and required one read-only query.
Responses with multiple code blocks, invalid SQL, or truncated generations were recorded
as nulls and counted as incorrect (1 of 500).
The benchmark does not isolate the effect of graph traversal or expert modeling.

## Reproduce the score

1. Restore the consolidated PostgreSQL dump (SHA-256 in [metrics](metrics.json)).
   Configure the [official evaluator](https://github.com/bird-bench/mini_dev/blob/1c49a375e76c471e218564da3f4617513d33e371/evaluation/evaluation_ex.py) to use that read-only connection.
2. Read the pinned PostgreSQL JSONL in question ID order, 0 through 499.
   Write each reference as SQL, tab, db_id, newline to gold.sql.
3. Run the command below from the evaluator directory, using absolute paths
   for the downloaded annotations, predictions, gold file and a new log.

```sh
python evaluation_ex.py --sql_dialect PostgreSQL --num_cpus 2 --meta_time_out 30 \
  --predicted_sql_path predict.json --ground_truth_path gold.sql --db_root_path . \
  --diff_json_path mini_dev_postgresql.jsonl --output_log_path replay.txt
```

[Predictions](predict.json) are in upstream order. We changed only the PostgreSQL connection
in the pinned scorer. Configuration and input fingerprints are in [config.json](config.json).
Token totals and latency measure generation, excluding retrieval and scoring.
