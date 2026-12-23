import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts import gold_review


class GoldReviewTests(unittest.TestCase):
    def test_custom_review_paths_require_unchanged_evidence_and_decision(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            draft = directory / "draft.jsonl"
            sheet = directory / "sheet.csv"
            reviewed = directory / "reviewed.jsonl"
            row = json.loads((gold_review.ROOT / "evaluation/gold_questions_test_v2_draft.jsonl")
                             .read_text().splitlines()[0])
            draft.write_text(json.dumps(row, ensure_ascii=False) + "\n")
            chunks = {item["chunk_id"]: item for item in gold_review.rows(
                gold_review.ROOT / "data/processed/chunks_legal.jsonl")}
            files = {item["file_id"]: item for item in gold_review.rows(
                gold_review.ROOT / "data/manifests/files.jsonl")}
            decision = {**gold_review.review_fields(row, chunks, files),
                        "reviewer_decision": "approved", "reviewer_name": "Project Owner", "reviewer_note": ""}
            with sheet.open("w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(decision))
                writer.writeheader()
                writer.writerow(decision)
            gold_review.apply(draft, sheet, reviewed, expected_count=1)
            self.assertEqual(gold_review.rows(reviewed)[0]["review_status"], "approved")

            reviewed.unlink()
            decision["question"] = "modified question"
            with sheet.open("w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(decision))
                writer.writeheader()
                writer.writerow(decision)
            with self.assertRaises(ValueError):
                gold_review.apply(draft, sheet, reviewed, expected_count=1)
            self.assertFalse(reviewed.exists())


if __name__ == "__main__":
    unittest.main()
