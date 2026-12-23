"""An AI review must be tied to the actual answer record and preserve human fields."""

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluation.merge_benchmark_50_review import main, record_digest


class BenchmarkReviewTests(unittest.TestCase):
    def test_join_rejects_wrong_hash_then_preserves_human_fields(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            answers = [{"question_id": f"q{i}", "answer": "source"} for i in range(50)]
            (directory / "answers.jsonl").write_text("".join(json.dumps(r) + "\n" for r in answers))
            with (directory / "scores_50.csv").open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=["question_id", "expected_status", "automatic_score_100",
                                                            "human_content_score_0_4", "reviewer_decision"])
                writer.writeheader()
                writer.writerows({"question_id": r["question_id"], "expected_status": "answerable",
                                 "automatic_score_100": 80, "human_content_score_0_4": "",
                                 "reviewer_decision": ""} for r in answers)
            reviews = [{"question_id": r["question_id"], "answer_record_sha256": record_digest(r),
                        "reviewer_type": "independent_AI_not_human", "ai_content_score_0_4": 3,
                        "ai_raw_content_score_0_4": 4, "ai_verdict": "partial", "ai_reason": "Thiếu một ý.",
                        "raw_reason": "Nguồn đủ."} for r in answers]
            review_path = directory / "review.jsonl"
            reviews[0]["answer_record_sha256"] = "wrong"
            review_path.write_text("".join(json.dumps(r) + "\n" for r in reviews))
            args = ["merge", "--run-dir", str(directory), "--review", str(review_path)]
            with patch("sys.argv", args):
                with self.assertRaisesRegex(ValueError, "answer hash"):
                    main()
            reviews[0]["answer_record_sha256"] = record_digest(answers[0])
            review_path.write_text("".join(json.dumps(r) + "\n" for r in reviews))
            with patch("sys.argv", args):
                main()
            with (directory / "scores_50_with_ai_review.csv").open(encoding="utf-8-sig") as stream:
                joined = list(csv.DictReader(stream))
            self.assertEqual(len(joined), 50)
            self.assertEqual(joined[0]["human_content_score_0_4"], "")
            self.assertEqual(joined[0]["reviewer_decision"], "")
            self.assertEqual(joined[0]["ai_content_score_0_4"], "3")


if __name__ == "__main__":
    unittest.main()
