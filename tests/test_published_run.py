# Copyright (c) 2026 Freedo Tech. All rights reserved.

import unittest
import json
from pathlib import Path
import shutil
import tempfile

from runner.verify_published_run import verify_bundle


class PublishedRunTests(unittest.TestCase):
    def test_current_evidence_enabled_run_matches_published_score(self):
        summary = verify_bundle()
        self.assertEqual(summary["fallback"]["combined_matched"], 312)
        self.assertEqual(summary["fallback"]["combined_ex_percent"], 62.4)

    def test_verifier_rejects_duplicate_question_ids(self):
        source = Path(__file__).resolve().parents[1] / "execution" / "evidence-enabled"
        with tempfile.TemporaryDirectory() as temporary:
            results = Path(temporary) / "evidence-enabled"
            shutil.copytree(source, results)
            path = results / "cases.json"
            cases = json.loads(path.read_text())
            cases[1]["question_id"] = cases[0]["question_id"]
            path.write_text(json.dumps(cases))
            with self.assertRaisesRegex(ValueError, "official BIRD question order"):
                verify_bundle(results)


if __name__ == "__main__":
    unittest.main()
