# Copyright (c) 2026 Freedo Tech. All rights reserved.

"""Generate BIRD Mini-Dev PostgreSQL predictions with Qwen4-Max."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import time

import requests
import sqlglot
from sqlglot import exp

API = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
OPTIONS = {"temperature": 0, "max_tokens": 2048, "enable_thinking": False}
DELIMITER = "\t----- bird -----\t"
DATASET_REVISION = "5b256b5a9c17478f06ed6912612e9a14d17065c8"


def one_read_only_query(answer):
    blocks = re.findall(r"```(?:sql|postgresql)?\s*(.*?)\s*```", answer, re.S | re.I)
    if len(blocks) > 1:
        return None
    sql = blocks[0] if blocks else answer
    if DELIMITER in sql:
        return None
    try:
        statements = sqlglot.parse(sql, read="postgres")
        if len(statements) != 1 or not isinstance(statements[0], exp.Query):
            return None
        forbidden = (exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Command, exp.Into, exp.Lock)
        if any(isinstance(node, forbidden) for node in statements[0].walk()):
            return None
    except sqlglot.errors.SqlglotError:
        return None
    return sql.strip()


def load_cases(path):
    cases = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if len(cases) != 500 or [c["question_id"] for c in cases] != list(range(500)):
        raise ValueError("Expected the pinned Mini-Dev PostgreSQL questions in official order")
    return cases


def make_prompts(cases, schemas, condition, retrieval):
    if condition == "two-hop":
        if not retrieval or len(retrieval) != 500:
            raise ValueError("Two-hop generation requires 500 frozen retrieval records")
    prompts = []
    for case in cases:
        hit = retrieval[case["question_id"]] if retrieval else {}
        if retrieval and (hit["question_id"], hit["db_id"]) != (case["question_id"], case["db_id"]):
            raise ValueError(f"Retrieval mismatch at question {case['question_id']}")
        hint = ""
        if hit.get("retrieved_datasets"):
            hint = ("Candidate tables and columns from semantic search (partial, possibly noisy; "
                    "use any schema item needed):\n" + json.dumps({
                        "tables": hit["retrieved_datasets"], "columns": hit["retrieved_columns"]
                    }) + "\n")
        schema = schemas[case["db_id"]]
        prompt = ("Write one read-only PostgreSQL SELECT query. Return SQL only, no explanation. "
                  "Use exact identifiers, quoting mixed case and reserved words. Use the schema and examples "
                  "to infer values. Return only the requested columns, in order.\nSchema:\n" + schema + "\n" + hint
                  + "Question: " + case["question"] + "\nEvidence: " + (case["evidence"] or ""))
        prompts.append((case["question_id"], case["db_id"], prompt))
    return prompts


def qwen(session, key, prompt):
    started = time.monotonic()
    for attempt in range(12):
        try:
            response = session.post(API,
                headers={"Authorization": f"Bearer {key}"},
                json={"model": "qwen4-max", "messages": [{"role": "user", "content": prompt}], **OPTIONS},
                timeout=(10, 360))
        except requests.RequestException:
            if attempt == 11:
                raise RuntimeError("Qwen request failed after retry limit") from None
            time.sleep(min(2 ** attempt, 60))
            continue
        if response.status_code == 429 or response.status_code >= 500:
            if attempt == 11:
                raise RuntimeError(f"Qwen request failed after retry limit (HTTP {response.status_code})")
            retry_after = response.headers.get("Retry-After", "")
            time.sleep(min(int(retry_after) if retry_after.isdigit() else 2 ** attempt, 120))
            continue
        if not response.ok:
            raise RuntimeError(f"Qwen request rejected (HTTP {response.status_code}); response body suppressed")
        data = response.json()
        choice = data["choices"][0]
        answer = choice["message"].get("content") or ""
        usage = data.get("usage", {})
        sql = one_read_only_query(answer) if choice.get("finish_reason") == "stop" else None
        return {"sql": sql, "answer": answer, "stop": choice.get("finish_reason"),
                "input_tokens": usage.get("prompt_tokens", 0),
                "output_tokens": usage.get("completion_tokens", 0),
                "elapsed_ms": round((time.monotonic() - started) * 1000)}
    raise RuntimeError("Qwen request failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-jsonl", type=Path, required=True)
    parser.add_argument("--schema-json", type=Path, required=True)
    parser.add_argument("--condition", choices=("schema-only", "two-hop"), required=True)
    parser.add_argument("--retrieval-json", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, choices=range(1, 501), default=500)
    args = parser.parse_args()
    if args.condition == "two-hop" and not args.retrieval_json:
        parser.error("--retrieval-json is required for two-hop")
    cases = load_cases(args.dataset_jsonl)
    schemas = json.loads(args.schema_json.read_text())
    retrieval = None
    if args.retrieval_json:
        retrieval = json.loads(args.retrieval_json.read_text())["results"]
    prompts = make_prompts(cases, schemas, args.condition, retrieval)
    if os.getenv("BIRD_DRY_RUN") == "1":
        print("questions:", len(prompts))
        print("prompts_sha256:", hashlib.sha256(json.dumps(prompts).encode()).hexdigest())
        return
    key = os.getenv("QWEN_API_KEY")
    if not key:
        parser.error("set QWEN_API_KEY in the environment")
    args.output.mkdir(parents=True, exist_ok=True)
    predictions, trials = {}, []
    with requests.Session() as session:
        for qid, db_id, prompt in prompts[:args.limit]:
            trial = qwen(session, key, prompt)
            trials.append(trial)
            predictions[str(qid)] = trial["sql"] + DELIMITER + db_id if trial["sql"] else None
            if qid < 3 or (qid + 1) % 25 == 0:
                print(qid + 1, "processed;", sum(v is not None for v in predictions.values()), "valid SQL", flush=True)
    if args.limit == 500:
        (args.output / "predict.json").write_text(json.dumps(predictions, indent=2) + "\n")
        elapsed = sorted(r["elapsed_ms"] for r in trials)
        metrics = {"cases": len(trials), "rejected": sum(v is None for v in predictions.values()),
                   "input_tokens": sum(r["input_tokens"] for r in trials),
                   "output_tokens": sum(r["output_tokens"] for r in trials),
                   "p50_ms": statistics.median(elapsed), "p95_ms": elapsed[474]}
        (args.output / "generation-metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    else:
        (args.output / "partial-predictions.json").write_text(json.dumps(predictions, indent=2) + "\n")


if __name__ == "__main__":
    main()
