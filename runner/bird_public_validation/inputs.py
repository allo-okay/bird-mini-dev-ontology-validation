# Copyright (c) 2026 Freedo Tech. All rights reserved.

"""Fetch pinned BIRD metadata and parse its documented PostgreSQL inputs."""

import hashlib
import csv
import io
import json
import urllib.request
from pathlib import Path

from sqlglot import exp, parse

REPOSITORY = "https://huggingface.co/datasets/birdsql/bird_mini_dev"
REVISION = "5b256b5a9c17478f06ed6912612e9a14d17065c8"
FILES = (
    "README.md",
    "data/manifest.json",
    "data/mini_dev_postgresql.jsonl",
    "baseline_inference/schemas/postgresql.json",
)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch_pinned_inputs(output):
    output = Path(output)
    hashes = {}
    for name in FILES:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(f"{REPOSITORY}/resolve/{REVISION}/{name}", timeout=120) as response:
            target.write_bytes(response.read())
        hashes[name] = sha256(target)
    manifest = json.loads((output / "data/manifest.json").read_text())
    if hashes["data/mini_dev_postgresql.jsonl"] != manifest["files"]["postgresql"]["sha256"]:
        raise ValueError("PostgreSQL annotation hash differs from upstream manifest")
    lock = {
        "repository": REPOSITORY,
        "revision": REVISION,
        "dialect": "postgresql",
        "release": manifest["release"],
        "license": "CC-BY-SA-4.0",
        "files": hashes,
    }
    (output / "source-lock.json").write_text(json.dumps(lock, indent=2) + "\n")
    return lock


def read_cases(source):
    source = Path(source)
    lock = json.loads((source / "source-lock.json").read_text())
    for name, expected in lock["files"].items():
        if sha256(source / name) != expected:
            raise ValueError(f"Source changed since download: {name}")
    return [
        json.loads(line)
        for line in (source / "data/mini_dev_postgresql.jsonl").read_text().splitlines()
        if line.strip()
    ]


def read_descriptions(directory):
    result = {}
    for path in sorted(Path(directory).glob("*.csv")):
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            text = path.read_text(encoding="cp1252")
        for row in csv.DictReader(io.StringIO(text)):
            column = (row.get("original_column_name") or "").strip()
            if column:
                result[(path.stem, column)] = {
                    key.strip(): (value or "").strip()
                    for key, value in row.items()
                    if key
                }
    return result


def parse_schema(ddl):
    """Parse PostgreSQL table names, fields, keys and safe column descriptions."""
    tables, descriptions = [], {}
    for statement in parse(ddl, read="postgres"):
        if statement is None:
            continue
        if not isinstance(statement, exp.Create) or statement.kind != "TABLE":
            raise ValueError(f"Unexpected BIRD schema statement: {statement.key}")
        schema = statement.this
        table = {"name": schema.this.name, "columns": [], "primary_key": [], "foreign_keys": []}
        for item in schema.expressions:
            if isinstance(item, exp.ColumnDef):
                table["columns"].append({"name": item.name, "type": item.kind.sql(dialect="postgres")})
                text = " ".join(comment.split("; example:", 1)[0].strip() for comment in item.comments or [])
                if text:
                    descriptions[(table["name"].lower(), item.name.lower())] = {"description": text}
            elif isinstance(item, exp.PrimaryKey):
                table["primary_key"] = [column.name for column in item.expressions]
            elif isinstance(item, exp.ForeignKey):
                target = item.args["reference"].this
                table["foreign_keys"].append([
                    {"id": len(table["foreign_keys"]), "from": column.name,
                     "table": target.this.name, "to": key.name}
                    for column, key in zip(item.expressions, target.expressions, strict=True)
                ])
            else:
                raise ValueError(f"Unexpected constraint on {table['name']}: {item.key}")
        tables.append(table)
    return tables, descriptions
