"""Scoring and checkpoint boundaries for the independent 50-question benchmark."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluation.benchmark_legal_50 import digest, generate, load_dataset, score_question, validate_prefix


class Benchmark50Tests(unittest.TestCase):
    def setUp(self):
        self.question = {"question_id": "q", "category": "single_clause", "question": "Câu hỏi?",
                         "gold_answer": "Trong 30 ngày.", "expected_status": "answerable",
                         "gold_chunk_ids": ["a", "b"], "gold_evidence_groups": [["a"], ["b"]],
                         "required_phrases": ["30 ngày"], "gold_citations": []}
        self.found = {"retrieval_wall_seconds": 0.1,
                      "retrieval": {"results": [{"chunk_id": "a"}, {"chunk_id": "b"}]}}
        self.answer = {"status": "needs_human_review", "gate_status": "answerable",
                       "generation_requests": 1, "evidence": [{"citation_id": "S1", "chunk_id": "a"}],
                       "citation_check": {"status": "needs_human_review", "used_citations": ["S1"]},
                       "claims": [{"text": "Trong 130 ngày."}], "elapsed_seconds": {"generation": 1.1},
                       "staged_total_seconds": 1.2}

    def test_numeric_phrase_is_not_matched_inside_other_number(self):
        row = score_question(self.question, self.found, self.answer)
        self.assertEqual(row["required_phrase_coverage_proxy"], 0)
        self.assertEqual(row["gold_citation_coverage"], 0.5)
        self.assertEqual(row["automatic_score_100"], 60)

    def test_source_retrieval_alone_does_not_get_full_answer_credit(self):
        answer = copy.deepcopy(self.answer)
        answer.update({"status": "insufficient_evidence", "gate_status": "insufficient_evidence",
                       "generation_requests": 0, "claims": [], "citation_check": {}})
        row = score_question(self.question, self.found, answer)
        self.assertEqual(row["automatic_score_100"], 30)
        self.assertEqual(row["expected_behavior_pass"], 0)

    def test_negative_requires_correct_status_and_no_model_request(self):
        q = {**self.question, "expected_status": "needs_clarification", "gold_chunk_ids": [],
             "gold_evidence_groups": []}
        answer = {**self.answer, "status": "needs_clarification", "gate_status": "needs_clarification"}
        self.assertEqual(score_question(q, self.found, answer)["automatic_score_100"], 0)
        answer["generation_requests"] = 0
        self.assertEqual(score_question(q, self.found, answer)["automatic_score_100"], 100)

    def test_resume_rejects_skipped_or_duplicate_ids(self):
        with self.assertRaises(ValueError):
            validate_prefix([{"question_id": "b"}], [{"question_id": "a"}, {"question_id": "b"}])

    def test_dataset_has_fifty_source_linked_questions(self):
        questions = load_dataset("evaluation/legal_benchmark_50.jsonl")
        self.assertEqual(len(questions), 50)
        self.assertEqual(sum(q["expected_status"] == "answerable" for q in questions), 40)

    def test_resume_rejects_changed_completed_answer_body(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            questions = [{"question_id": f"q{i}"} for i in range(50)]
            content = "".join(json.dumps(row) + "\n" for row in questions)
            (directory / "retrieval.jsonl").write_text(content)
            (directory / "retrieval.sha256").write_text(digest(directory / "retrieval.jsonl"))
            (directory / "answers.jsonl").write_text(content)
            (directory / "answers.sha256").write_text(digest(directory / "answers.jsonl"))
            changed = content.replace('"q0"}', '"q0", "review_draft": "tampered"}')
            (directory / "answers.jsonl").write_text(changed)
            with patch("evaluation.benchmark_legal_50.verify_manifest", return_value={}):
                with self.assertRaisesRegex(ValueError, "generation checkpoint hash changed"):
                    generate(questions, directory, Path("unused"), True)


if __name__ == "__main__":
    unittest.main()
