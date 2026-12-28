# Copyright (c) 2026 Freedo Tech. All rights reserved.

"""Portable schema parsing, reference extraction, and retrieval scoring."""

from collections import defaultdict
from statistics import mean

from sqlglot import exp, parse, parse_one
from sqlglot.optimizer.pushdown_projections import pushdown_projections
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import traverse_scope
from sqlglot.schema import MappingSchema

def parse_schema(ddl):
    """Read tables, keys and column descriptions without executing the DDL."""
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
                # Upstream inline comments end with sampled values; keep only the definition.
                text = " ".join(comment.split("; example:", 1)[0].strip() for comment in item.comments or [])
                if text:
                    descriptions[(table["name"].lower(), item.name.lower())] = {"description": text}
            elif isinstance(item, exp.PrimaryKey):
                table["primary_key"] = [column.name for column in item.expressions]
            elif isinstance(item, exp.ForeignKey):
                target = item.args["reference"].this
                table["foreign_keys"].append([
                    {"id": len(table["foreign_keys"]), "from": column.name, "table": target.this.name, "to": key.name}
                    for column, key in zip(item.expressions, target.expressions, strict=True)
                ])
            else:
                raise ValueError(f"Unexpected constraint on {table['name']}: {item.key}")
        tables.append(table)
    return tables, descriptions


def gold_datasets(sql):
    """Return physical BIRD table names referenced by a PostgreSQL gold query."""
    tree = parse_one(sql, read="postgres")
    ctes = {cte.alias_or_name.casefold() for cte in tree.find_all(exp.CTE)}
    return sorted({
        table.name.casefold()
        for table in tree.find_all(exp.Table)
        if table.name and table.name.casefold() not in ctes
    })


def _recall(found, expected):
    return len(found & expected) / len(expected) if expected else None


def _precision(found, expected):
    return len(found & expected) / len(found) if found else 0.0


def summarize(rows):
    usable = [row for row in rows if row["status"] == "ok"]
    grouped = defaultdict(list)
    for row in usable:
        grouped[row["difficulty"]].append(row)

    def metrics(items):
        if not items:
            return {"cases": 0, "mean_dataset_recall": None, "complete_dataset_coverage": None,
                "mean_dataset_precision": None}
        return {
            "cases": len(items),
            "mean_dataset_recall": round(sum(x["dataset_recall"] for x in items) / len(items), 4),
            "complete_dataset_coverage": round(sum(x["dataset_recall"] == 1 for x in items) / len(items), 4),
            "mean_dataset_precision": round(sum(x["dataset_precision"] for x in items) / len(items), 4),
        }

    return {"overall": metrics(usable), "by_difficulty": {key: metrics(value) for key, value in sorted(grouped.items())}}


def gold_columns(sql, schema):
    """Resolve aliases to base tables, including predicates, joins and correlated references."""
    tree = qualify(parse_one(sql, read="postgres"), dialect="postgres",
                   schema=MappingSchema(schema, dialect="postgres", normalize=False))
    # Expand projected stars but drop unused intermediate projections (e.g. Q184).
    tree = pushdown_projections(tree, dialect="postgres")
    columns = set()
    for scope in traverse_scope(tree):
        for column in scope.columns:
            source = scope.sources.get(column.table)
            # Derived outputs are handled in their own scope. Correlated columns
            # are also reported by SQLGlot in the scope that owns their table.
            if isinstance(source, exp.Table):
                if column.name not in schema[source.name]:
                    raise ValueError(f"Unknown column: {source.name}.{column.name}")
                columns.add(f"{source.name}.{column.name}")
    if not columns:
        raise ValueError("No physical column references to score")
    return sorted(columns)


def score_columns(expected, retrieved):
    hits = len(set(expected).intersection(retrieved))
    return {
        "expected_columns": expected, "retrieved_columns": retrieved,
        "column_recall": hits / len(expected),
        "column_precision": hits / len(retrieved) if retrieved else 0.0,
    }


def column_metrics(rows):
    return {
        "cases": len(rows),
        "mean_column_recall": round(mean(r["column_recall"] for r in rows), 4),
        "mean_column_precision": round(mean(r["column_precision"] for r in rows), 4),
        "full_coverage_cases": sum(r["column_recall"] == 1 for r in rows),
        "empty_cases": sum(not r["retrieved_columns"] for r in rows),
        "mean_columns": mean(len(r["retrieved_columns"]) for r in rows),
    }
