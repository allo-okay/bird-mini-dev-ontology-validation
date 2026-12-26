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

## Reproduction

See the [standalone runner instructions](../runner/README.md) for prompt fingerprint verification, prediction generation, and official EX replay.
