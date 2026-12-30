# Copyright (c) 2026 Freedo Tech. All rights reserved.

"""Verify the sanitized BIRD Agent + Semantic outcome summary."""

import json
from collections import Counter
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "execution" / "evidence-enabled"


def read_json(path):
    return json.loads(path.read_text())


def score_from_output(path):
    text = path.read_text()
    counts = re.findall(r"^count\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$", text, re.M)
    scores = re.findall(r"^EX\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$", text, re.M)
    if counts != [("8", "32", "460", "500")] or len(scores) != 1:
        raise ValueError(f"Unexpected BIRD evaluator output in {path}")
    return float(scores[0][-1])


def verify_bundle(results=RESULTS):
    summary = read_json(results / "summary.json")
    cases = read_json(results / "cases.json")
    if len(cases) != summary["questions"] or [row["question_id"] for row in cases] != list(range(500)):
        raise ValueError("Expected 500 unique cases in official BIRD question order")

    primary = Counter(row["agent_outcome"] for row in cases)
    fallback = Counter(row["semantic_fallback"] for row in cases)
    if set(primary) - {"matched", "different_result", "execution_error"}:
        raise ValueError("Unexpected primary outcome")
    if set(fallback) - {"not_attempted", "matched", "different_result", "unusable"}:
        raise ValueError("Unexpected Semantic fallback outcome")
    if any((row["agent_outcome"] == "execution_error") != (row["semantic_fallback"] != "not_attempted")
           for row in cases):
        raise ValueError("Fallback eligibility does not match primary execution status")

    primary_summary = summary["primary"]
    fallback_summary = summary["fallback"]
    if primary != Counter({"matched": 310, "different_result": 165, "execution_error": 25}):
        raise ValueError(f"Unexpected primary outcome counts: {dict(primary)}")
    if fallback != Counter({"not_attempted": 475, "matched": 2, "different_result": 8, "unusable": 15}):
        raise ValueError(f"Unexpected fallback outcome counts: {dict(fallback)}")
    if primary_summary["matched"] != primary["matched"] or primary_summary["successful_executions"] != 475:
        raise ValueError("Primary summary does not match the case outcomes")
    if fallback_summary["attempted"] != 25 or fallback_summary["accepted_for_official_replay"] != 10:
        raise ValueError("Fallback summary does not match the case outcomes")
    combined = primary["matched"] + fallback["matched"]
    if combined != fallback_summary["combined_matched"]:
        raise ValueError("Combined correct count does not match the case outcomes")

    primary_ex = score_from_output(results / "official-ex-primary.txt")
    combined_ex = score_from_output(results / "official-ex.txt")
    if primary_ex != primary_summary["ex_percent"] or combined_ex != fallback_summary["combined_ex_percent"]:
        raise ValueError("Official EX output does not match the published summary")
    if combined != 312 or combined_ex != 62.4:
        raise ValueError("Unexpected evidence-enabled result")
    return summary


def main():
    summary = verify_bundle()
    print(f"Verified {summary['questions']} sanitized cases")
    print(f"Primary Agent + Semantic discovery: {summary['primary']['matched']}/500 ({summary['primary']['ex_percent']:.2f}%)")
    print(f"With Semantic fallback: {summary['fallback']['combined_matched']}/500 ({summary['fallback']['combined_ex_percent']:.2f}%)")


if __name__ == "__main__":
    main()
