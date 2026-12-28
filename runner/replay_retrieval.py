# Copyright (c) 2026 Freedo Tech. All rights reserved.

"""Score frozen candidates against reference SQL from the pinned upstream release."""

import argparse
import hashlib
import json
from pathlib import Path

from retrieval_metrics import (
    _precision,
    _recall,
    column_metrics,
    gold_columns,
    gold_datasets,
    parse_schema,
    score_columns,
    summarize,
)


def read_pinned(path, key, lock):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != lock["files"][key]:
        raise ValueError(f"Unexpected dataset checksum: {path}")
    return data.decode("utf-8")


def replay(dataset, schema_file, snapshot):
    lock = json.loads(Path(__file__).with_name("dataset.lock.json").read_text())
    cases = [json.loads(line) for line in read_pinned(
        dataset, "data/mini_dev_postgresql.jsonl", lock
    ).splitlines()]
    ddl = json.loads(read_pinned(schema_file, "baseline_inference/schemas/postgresql.json", lock))
    schemas = {
        db: {table["name"]: {c["name"]: c["type"] for c in table["columns"]}
             for table in parse_schema(sql)[0]}
        for db, sql in ddl.items()
    }
    rows = json.loads(snapshot.read_text())
    keys = {(row["db_id"], row["question_id"]) for row in rows}
    expected = {(case["db_id"], case["question_id"]) for case in cases}
    if len(rows) != 500 or len(keys) != 500 or keys != expected:
        raise ValueError("Snapshot must contain each of the 500 upstream cases exactly once")
    cases = {(case["db_id"], case["question_id"]): case for case in cases}
    table_rows, column_rows = [], []
    for row in rows:
        case = cases[row["db_id"], row["question_id"]]
        gold = set(gold_datasets(case["SQL"]))
        found = {name.casefold() for name in row["retrieved_datasets"]}
        table_rows.append({
            "status": "ok",
            "difficulty": case["difficulty"],
            "dataset_recall": _recall(found, gold),
            "dataset_precision": _precision(found, gold),
        })
        column_rows.append(score_columns(
            gold_columns(case["SQL"], schemas[case["db_id"]]), row["retrieved_columns"]
        ))
    return {"tables": summarize(table_rows), "columns": column_metrics(column_rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-jsonl", type=Path, required=True)
    parser.add_argument("--schema-json", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(replay(args.dataset_jsonl, args.schema_json, args.snapshot), indent=2))


if __name__ == "__main__":
    main()
