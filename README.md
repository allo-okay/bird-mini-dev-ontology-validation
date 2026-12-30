# BIRD Mini-Dev Semantic Validation

[![Benchmark site](https://img.shields.io/badge/benchmark-site-24634c?style=for-the-badge)](https://allo-okay.github.io/bird-mini-dev-ontology-validation/)

This repository publishes three distinct BIRD Mini-Dev PostgreSQL measurements. The current full-stack result is the main execution result.

| Measurement | Result | What it measures |
| --- | ---: | --- |
| Agent + Semantic discovery, Qwen4-Max, evidence, Semantic fallback | **62.40% (312/500)** | Current full-stack run, scored by the pinned upstream PostgreSQL evaluator |
| Agent + Semantic discovery, before fallback | 62.00% (310/500) | Primary Agent-generated SQL over all questions |
| Direct Semantic retrieval | One hop raised table recall from 79.75% to 90.42% | Model-free table and column discovery across five graph settings |

The primary run produced 310 matching results, 165 executable queries with different results, and 25 validation or execution failures. Semantic fallback was attempted only for those 25 failures. Ten fallback queries were accepted for official replay, two matched the reference, and eight returned different results. The combined score is 312 matching questions.

The run used Qwen4-Max with thinking enabled, temperature 0, and an 8,192-token output limit. BIRD evidence was supplied where present in the released question set, for 365 questions. The evaluator held the 30-second timeout and used the BIRD Mini-Dev PostgreSQL EX implementation at revision `1c49a375e76c471e218564da3f4617513d33e371`.

This score measures the combined model, evidence, Agent, Semantic discovery, and fallback configuration. It does not isolate the effect of ontology quality. The earlier qwen-plus path comparison and model-profile pilot are described in the [method](site/docs/method.md). The direct retrieval results remain a separate experiment because they did not use an Agent or a model.

## Published result package

- [`execution/evidence-enabled/summary.json`](execution/evidence-enabled/summary.json) contains sanitized run configuration and score totals.
- [`execution/evidence-enabled/cases.json`](execution/evidence-enabled/cases.json) contains question IDs, difficulty, and outcome categories. It has no question text, SQL, rows, or credentials.
- [`execution/evidence-enabled/official-ex-primary.txt`](execution/evidence-enabled/official-ex-primary.txt) and [`official-ex.txt`](execution/evidence-enabled/official-ex.txt) contain the official evaluator outputs for the primary and combined runs.
- [`runner/verify_published_run.py`](runner/verify_published_run.py) verifies the case totals, fallback eligibility, and published scorer outputs.

Run the package checks with:

```sh
python runner/verify_published_run.py
python -m unittest discover -s tests -p 'test_published_run.py'
```

The full-stack service implementation and generated SQL are outside this publication package. The standalone BIRD `runner/score.py` can score a locally supplied prediction file against a separately provisioned BIRD PostgreSQL snapshot.

## Retrieval experiment

The independent retrieval experiment ran without an Agent or an LLM. It reports table and column recall, precision, and complete coverage for baseline, graph-off, one-hop, two-hop, and shortest-path retrieval. See [`retrieval/README.md`](retrieval/README.md) for the measurements and replay instructions.

## Dataset

BIRD Mini-Dev source: [birdsql/bird_mini_dev](https://huggingface.co/datasets/birdsql/bird_mini_dev), licensed CC BY-SA 4.0. This repository keeps the pinned dataset revision and publishes sanitized results. Check the upstream dataset license before reuse.
