import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class EvaluationFreezeTests(unittest.TestCase):
    def test_test_gate_checks_gold_and_dev_report_without_trusting_frozen_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            gold_path = directory / "gold.jsonl"
            report_path = directory / "dev.json"
            frozen_path = directory / "frozen.json"
            output = directory / "test_results"
            gold = [{"question_id": f"q{i:03d}", "split": "dev" if i < 60 else "test",
                     "corpus_version": "test_corpus", "review_status": "approved",
                     "review_source": "owner_gold_review_sheet", "reviewer_name": "QA",
                     "reviewed_on": "2026-10-24"} for i in range(99)]
            command = [sys.executable, "-m", "evaluation.evaluate_legal_retrieval",
                       "--split", "test", "--gold", str(gold_path),
                       "--frozen-config", str(frozen_path), "--configurations", "C",
                       "--index-dir", str(directory / "absent_index"), "--output-dir", str(output)]

            def write_artifacts(configurations):
                gold_path.write_text("".join(json.dumps(row) + "\n" for row in gold))
                gold_hash = hashlib.sha256(gold_path.read_bytes()).hexdigest()
                report = {"status": "REVIEWED_EVALUATION", "split": "dev",
                          "selected_question_ids": [row["question_id"] for row in gold[:60]],
                          "gold_sha256": gold_hash, "corpus_version": "test_corpus",
                          "configurations": configurations}
                report_path.write_text(json.dumps(report))
                frozen_path.write_text(json.dumps({"status": "frozen_after_approved_dev",
                                                   "configuration": "C", "corpus_version": "test_corpus",
                                                   "gold_sha256": gold_hash,
                                                   "dev_report_path": str(report_path),
                                                   "dev_report_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest()}))

            write_artifacts({name: {"questions": 60} for name in "ABCD"})
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("100 source-reviewed gold labels", result.stderr)
            self.assertFalse(output.exists())

            gold.append({**gold[-1], "question_id": "q099"})
            write_artifacts({name: {"questions": 60} for name in "ABC"})
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("compare A/B/C/D", result.stderr)
            self.assertFalse(output.exists())

    def test_unreviewed_test_is_locked_before_loading_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "test_results"
            result = subprocess.run(
                [sys.executable, "-m", "evaluation.evaluate_legal_retrieval",
                 "--split", "test", "--gold", "evaluation/gold_questions_draft.jsonl",
                 "--frozen-config", "evaluation/config_freeze_template.json",
                 "--configurations", "C", "--output-dir", str(output)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("labels need human source review", result.stderr)
            self.assertFalse(output.exists())

    def test_freeze_requires_full_reviewed_gold_and_all_dev_branches(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            gold_path = directory / "gold.jsonl"
            report_path = directory / "dev.json"
            frozen_path = directory / "frozen.json"
            gold = [{"question_id": f"q{i:03d}", "split": "dev" if i < 60 else "test",
                     "corpus_version": "test_corpus", "review_status": "approved",
                     "review_source": "owner_gold_review_sheet", "reviewer_name": "QA",
                     "reviewed_on": "2026-10-24"} for i in range(100)]
            gold_path.write_text("".join(json.dumps(row) + "\n" for row in gold))
            report = {"status": "REVIEWED_EVALUATION", "split": "dev",
                      "selected_question_ids": [row["question_id"] for row in gold[:60]],
                      "gold_sha256": hashlib.sha256(gold_path.read_bytes()).hexdigest(),
                      "corpus_version": "test_corpus",
                      "configurations": {name: {"questions": 60} for name in "ABCD"}}
            command = [sys.executable, str(ROOT / "scripts/freeze_legal_retrieval.py"),
                       "--gold", str(gold_path), "--dev-report", str(report_path),
                       "--configuration", "C", "--output", str(frozen_path)]
            report_path.write_text(json.dumps(report))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(frozen_path.read_text())["configuration"], "C")

            frozen_path.unlink()
            report["configurations"].pop("D")
            report_path.write_text(json.dumps(report))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(frozen_path.exists())

            report["configurations"]["D"] = {"questions": 60}
            report_path.write_text(json.dumps(report))
            gold[0]["reviewer_name"] = ""
            gold_path.write_text("".join(json.dumps(row) + "\n" for row in gold))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(frozen_path.exists())

            gold[0]["reviewer_name"] = "QA"
            gold_path.write_text("".join(json.dumps(row) + "\n" for row in gold))
            report["configurations"]["D"]["questions"] = 59
            report_path.write_text(json.dumps(report))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(frozen_path.exists())


if __name__ == "__main__":
    unittest.main()
