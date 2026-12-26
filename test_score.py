# SPDX-License-Identifier: LicenseRef-SHIN09-Research-1.0
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import score

HERE = Path(__file__).resolve().parent
KEY = score.load(HERE / "reference" / "key.json")
QUESTIONS = [json.loads(line) for line in
             (HERE / "data" / "questions.jsonl").read_text(encoding="utf-8").splitlines()]


class PublicFiles(unittest.TestCase):
    def test_checksums(self):
        manifest = (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        for line in manifest:
            digest, file = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((HERE / file).read_bytes()).hexdigest(), digest, file)

    def test_submissions(self):
        self.assertEqual(score.evaluate({})["summary"]["joint"], 0)
        blank = score.load(HERE / "examples" / "blank.json")
        self.assertEqual(set(blank), set(KEY))
        self.assertEqual(score.evaluate(blank)["summary"]["correct"], 0)
        self.assertEqual(score.evaluate(score.load(HERE/"examples"/"one.json"))["summary"]["joint"], 1)
        with self.assertRaises(ValueError):
            score.evaluate({"unknown-id": {}})
        with self.assertRaises(ValueError):
            score.evaluate({QUESTIONS[0]["id"]: {"answerz": []}})
        with self.assertRaises(ValueError):
            score.evaluate([])
        with tempfile.TemporaryDirectory() as path:
            temp = Path(path) / "duplicate.json"
            temp.write_text('{"id": 1,"id": 2}', encoding="utf-8")
            with self.assertRaises(ValueError):
                score.load(temp)

    def test_question_ids(self):
        self.assertEqual(len(KEY), len(QUESTIONS))
        self.assertEqual({q["id"] for q in QUESTIONS}, set(KEY))

    def test_cases(self):
        cases = score.load(HERE / "data" / "cases.json")
        self.assertEqual(len(cases), 6)
        self.assertEqual(len(KEY), 60)
        for case in cases:
            records = case["records"]
            self.assertEqual([e["id"] for e in records], list(range(1,45)))
            for e in records:
                if e["kind"] == "correction":
                    self.assertTrue(1 <= e["corrects"] < e["id"])
            qs = [q for q in QUESTIONS if q["case_id"] == case["id"]]
            self.assertEqual(len(qs), 10)
            for q in qs:
                self.assertEqual(set(q), {"id", "case_id", "question", "options"})
                self.assertEqual(set(q["options"]), set("ABCD"))
                self.assertEqual(len(set(q["options"].values())), 4)
                self.assertIn(KEY[q["id"]]["answer"], q["options"])
                self.assertTrue(score.well_formed_ids(KEY[q["id"]]["evidence"], 44))

    def test_reference(self):
        result = score.evaluate(KEY)
        self.assertEqual(result["summary"]["joint"], 60)
        self.assertEqual(result["summary"]["correct_rate"], 1.0)

    def test_evidence_and_choice_are_separate(self):
        label = KEY["TX01-01"]["answer"].lower()
        for ev in ([3,3,9], [3], [True,9], [3,9,45], [], "3 9"):
            sub = {"TX01-01": {"answer": label, "evidence": ev}}
            self.assertTrue(score.evaluate(sub)["items"]["TX01-01"]["correct"])
            self.assertFalse(score.evaluate(sub)["items"]["TX01-01"]["joint"])
        r = score.evaluate({"TX01-01": {"answer": "?", "evidence": [9,3]}})
        self.assertEqual(r["summary"]["exact_evidence"], 1)
        self.assertEqual(r["summary"]["correct"], 0)


if __name__ == "__main__":
    unittest.main()
