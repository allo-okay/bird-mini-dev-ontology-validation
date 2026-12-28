# Copyright (c) 2026 Freedo Tech. All rights reserved.

import pytest
from bird_public_validation.inputs import parse_schema


def test_parse_schema_keeps_keys_and_removes_sample_values():
    ddl = """
    CREATE TABLE \"Region\" (\"Id\" bigint, PRIMARY KEY (\"Id\"));
    CREATE TABLE \"Site\" (
        \"Id\" bigint,
        \"Home region\" bigint -- Place of residence; example: [1234567]
        , PRIMARY KEY (\"Id\"),
        FOREIGN KEY (\"Home region\") REFERENCES \"Region\" (\"Id\")
    );
    """
    tables, descriptions = parse_schema(ddl)
    assert tables[1]["primary_key"] == ["Id"]
    assert tables[1]["foreign_keys"][0][0]["table"] == "Region"
    assert descriptions[("site", "home region")] == {"description": "Place of residence"}


def test_parser_rejects_non_schema_statements():
    with pytest.raises(ValueError, match="Unexpected BIRD schema statement"):
        parse_schema("CREATE TABLE example (id bigint); INSERT INTO example VALUES (1);")
