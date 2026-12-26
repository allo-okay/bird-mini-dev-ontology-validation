# Copyright (c) 2026 Freedo Tech. All rights reserved.

"""Replay BIRD Mini-Dev PostgreSQL EX with the pinned official evaluator."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import requests

REVISION = "1c49a375e76c471e218564da3f4617513d33e371"
FILES = {
    "evaluation_ex.py": "da1bbcd4530be83692d7c650c814ea9704bb710d0c953eb75d02ccb38233cf89",
    "evaluation_utils.py": "f6943d249caac5aeaef9bce21d43dbf29dcef85a0c965a76df032a9542f308bf",
}
DELIMITER = "\t----- bird -----\t"


def fetch(path, name, expected):
    url = f"https://raw.githubusercontent.com/bird-bench/mini_dev/{REVISION}/evaluation/{name}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.content
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Pinned BIRD evaluator checksum mismatch: {name}")
    path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--dataset-jsonl", type=Path, required=True)
    parser.add_argument("--output-log", type=Path, required=True)
    args = parser.parse_args()
    cases = [json.loads(line) for line in args.dataset_jsonl.read_text().splitlines() if line.strip()]
    predictions = json.loads(args.predictions.read_text())
    if len(cases) != 500 or list(predictions) != [str(i) for i in range(500)]:
        raise ValueError("Expected 500 questions and predictions in official order")
    args.output_log.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for name, digest in FILES.items():
            fetch(root / name, name, digest)
        helper = root / "evaluation_utils.py"
        source = helper.read_text()
        source, count = re.subn(
            r'psycopg2\.connect\(\s*"dbname=[^"]+"\s*\)',
            'psycopg2.connect("")', source,
        )
        if count != 1:
            raise ValueError("Unexpected PostgreSQL connection code in pinned evaluator")
        helper.write_text(source)
        predicted = root / "predictions.json"
        predicted.write_text(json.dumps(predictions))
        gold = root / "gold.sql"
        gold.write_text("".join(f"{case['SQL']}\t{case['db_id']}\n" for case in cases))
        difficulty = root / "difficulty.jsonl"
        difficulty.write_text("".join(json.dumps({"difficulty": case["difficulty"]}) + "\n" for case in cases))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PG")}
        for local, pg in (("BIRD_PGHOST", "PGHOST"), ("BIRD_PGPORT", "PGPORT"),
                          ("BIRD_PGUSER", "PGUSER"), ("BIRD_PGPASSWORD", "PGPASSWORD"),
                          ("BIRD_PGDATABASE", "PGDATABASE")):
            if os.getenv(local):
                env[pg] = os.environ[local]
        env["PGCONNECT_TIMEOUT"] = "5"
        subprocess.run([
            sys.executable, "-E", str(root / "evaluation_ex.py"),
            "--predicted_sql_path", str(predicted), "--ground_truth_path", str(gold),
            "--diff_json_path", str(difficulty), "--db_root_path", str(root),
            "--sql_dialect", "PostgreSQL", "--meta_time_out", "30", "--num_cpus", "2",
            "--output_log_path", str(args.output_log.resolve()),
        ], env=env, check=True)
    print(args.output_log.read_text())


if __name__ == "__main__":
    main()
