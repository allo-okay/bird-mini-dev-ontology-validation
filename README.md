# BIRD Mini-Dev Qwen4-Max semantic retrieval comparison

[![DeepWiki](https://img.shields.io/badge/DeepWiki-allo--okay%2Fbird--mini--dev--ontology--validation-blue.svg?style=for-the-badge&logo=data%3Aimage%2Fpng%3Bbase64%2CiVBORw0KGgoAAAANSUhEUgAAACwAAAAyCAYAAAAnWDnqAAAAAXNSR0IArs4c6QAAA05JREFUaEPtmUtyEzEQhtWTQyQLHNak2AB7ZnyXZMEjXMGeK%2FAIi%2BQuHrMnbChYY7MIh8g01fJoopFb0uhhEqqcbWTp06%2Fuv1saEDv4O3n3dV60RfP947Mm9%2FSQc0ICFQgzfc4CYZoTPAswgSJCCUJUnAAoRHOAUOcATwbmVLWdGoH%2F%2FPB8mnKqScAhsD0kYP3j%2FYt5LPQe2KvcXmGvRHcDnpxfL2zOYJ1mFwrryWTz0advv1Ut4CJgf5uhDuDj5eUcAUoahrdY%2F56ebRWeraTjMt%2F00Sh3UDtjgHtQNHwcRGOC98BJEAEymycmYcWwOprTgcB6VZ5JK5TAJ%2BfXGLBm3FDAmn6oPPjR4rKCAoJCal2eAiQp2x0vxTPB3ALO2CRkwmDy5WohzBDwSEFKRwPbknEggCPB%2FimwrycgxX2NzoMCHhPkDwqYMr9tRcP5qNrMZHkVnOjRMWwLCcr8ohBVb1OMjxLwGCvjTikrsBOiA6fNyCrm8V1rP93iVPpwaE%2BgO0SsWmPiXB%2Bjikdf6SizrT5qKasx5j8ABbHpFTx%2BvFXp9EnYQmLx02h1QTTrl6eDqxLnGjporxl3NL3agEvXdT0WmEost648sQOYAeJS9Q7bfUVoMGnjo4AZdUMQku50McDcMWcBPvr0SzbTAFDfvJqwLzgxwATnCgnp4wDl6Aa%2BAx283gghmj%2Bvj7feE2KBBRMW3FzOpLOADl0Isb5587h%2FU4gGvkt5v60Z1VLG8BhYjbzRwyQZemwAd6cCR5%2FXFWLYZRIMpX39AR0tjaGGiGzLVyhse5C9RKC6ai42ppWPKiBagOvaYk8lO7DajerabOZP46Lby5wKjw1HCRx7p9sVMOWGzb%2FvA1hwiWc6jm3MvQDTogQkiqIhJV0nBQBTU%2B3okKCFDy9WwferkHjtxib7t3xIUQtHxnIwtx4mpg26%2FHfwVNVDb4oI9RHmx5WGelRVlrtiw43zboCLaxv46AZeB3IlTkwouebTr1y2NjSpHz68WNFjHvupy3q8TFn3Hos2IAk4Ju5dCo8B3wP7VPr%2FFGaKiG%2BT%2Bv%2BTQqIrOqMTL1VdWV1DdmcbO8KXBz6esmYWYKPwDL5b5FA1a0hwapHiom0r%2FcKaoqr%2B27%2FXcrS5UwSMbQAAAABJRU5ErkJggg%3D%3D)](https://deepwiki.com/allo-okay/bird-mini-dev-ontology-validation)
[![Publish benchmark site](https://img.shields.io/github/actions/workflow/status/allo-okay/bird-mini-dev-ontology-validation/pages.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=GitHub%20Pages)](https://github.com/allo-okay/bird-mini-dev-ontology-validation/actions/workflows/pages.yml)

[![BIRD Mini-Dev · Ontology Retrieval Benchmark](media/readme-banner.jpg)](https://allo-okay.github.io/bird-mini-dev-ontology-validation/)

[Explore the interactive benchmark site](https://allo-okay.github.io/bird-mini-dev-ontology-validation/).

This repository publishes paired, full-set BIRD Mini-Dev PostgreSQL execution runs using Qwen4-Max:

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
- `README.md`: condition-specific method and result.

The [standalone runner](runner/README.md) documents prompt reconstruction, generation, and score replay. It includes only validation harness code from this project, not source from the private Foundation, Semantic, Platform, or Agent repositories. The frozen [two-hop retrieval input](retrieval/two-hop.json) contains only the candidate table and column names that were passed to Qwen; it excludes gold-column annotations.

The [retrieval report](retrieval/README.md) compares all five graph conditions and includes a replay command for table and column metrics on all 500 questions.

BIRD Mini-Dev source: [birdsql/bird_mini_dev](https://huggingface.co/datasets/birdsql/bird_mini_dev) (CC BY-SA 4.0). The predictions and scores are benchmark-derived outputs; consult the dataset's license and terms before redistribution or reuse.
