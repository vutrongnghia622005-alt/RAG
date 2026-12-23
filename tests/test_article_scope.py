"""Hierarchical retrieval must reach the model at the requested Article/Clause scope."""

import copy
import json
import tempfile
import unittest
from unittest.mock import patch

from src.generation.detailed_pipeline import _required_sections, plan_batches
from src.generation.legal_answer import build_evidence, load_pages
from src.generation.legal_pipeline import answer_from_retrieval
from src.retrieval.legal_retriever import LegalRetriever


class ArticleScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = LegalRetriever()
        cls.pages = load_pages()

    def article(self):
        question = "Giải thích toàn bộ Điều 45 Luật Đất đai 31/2024/QH15."
        retrieval = self.retriever.search_for_answer(question)
        evidence = build_evidence(retrieval, self.pages, question=question, max_results=None)
        self.assertFalse(evidence["rejected"])
        return question, retrieval, evidence

    def test_whole_article_is_one_model_context_with_all_source_text(self):
        question, retrieval, evidence = self.article()
        batches, groups = plan_batches(question, evidence, counter=lambda *args, **kwargs: 500)
        self.assertEqual(len(retrieval["results"]), 1)
        self.assertEqual(len(evidence["evidence"]), 1)
        self.assertEqual(len(batches), 1)
        self.assertEqual(groups, [])
        batch = batches[0]
        self.assertEqual(len(batch["pieces"]), 1)
        self.assertEqual(batch["context"]["claim_count"], 8)
        self.assertEqual(batch["context"]["output_tokens"], 4096)
        self.assertEqual(list(batch["context"]["source_quotes"]), ["S1"])
        self.assertIn(evidence["evidence"][0]["text"], batch["context"]["messages"][1]["content"])
        self.assertNotIn("[S2]", batch["context"]["messages"][1]["content"])
        self.assertIn(question, batch["context"]["messages"][1]["content"])
        self.assertEqual([anchor["header"] for anchor in batch["context"]["source_anchors"]],
                         [f"Khoản {index}:" for index in range(1, 9)])
        for anchor, member in zip(batch["context"]["source_anchors"], evidence["evidence"][0]["article_members"][1:]):
            text = evidence["evidence"][0]["text"][member["text_char_start"]:member["text_char_end"]]
            self.assertIn(anchor["quote"], text)

    def test_article_source_scope_does_not_erase_question_focus(self):
        question = "Điều 45 Luật Đất đai 31/2024/QH15 quy định về thừa kế thế nào?"
        retrieval = self.retriever.search_for_answer(question)
        evidence = build_evidence(retrieval, self.pages, question=question, max_results=None)
        batches, _ = plan_batches(question, evidence, counter=lambda *args, **kwargs: 500)
        self.assertEqual(len(batches), 1)
        self.assertEqual(len(batches[0]["pieces"]), 1)
        self.assertEqual(evidence["evidence"][0]["chunk_type"], "article_parent")
        self.assertIn(question, batches[0]["context"]["messages"][1]["content"])
        self.assertIn(evidence["evidence"][0]["text"], batches[0]["context"]["messages"][1]["content"])
        self.assertIsNone(batches[0]["context"]["ordered_headers"])

    def test_specific_clause_has_no_article_parent_or_other_clauses(self):
        question = "Khoản 2 Điều 45 Luật Đất đai 31/2024/QH15 quy định gì?"
        retrieval = self.retriever.search_for_answer(question)
        evidence = build_evidence(retrieval, self.pages, question=question, max_results=None)
        self.assertEqual(len(evidence["evidence"]), 1)
        self.assertEqual(evidence["evidence"][0]["clause"], "2")
        self.assertNotEqual(evidence["evidence"][0]["chunk_type"], "article_parent")
        self.assertEqual(_required_sections(question, evidence), [])

    def test_parent_member_trace_is_validated_not_trusted(self):
        question, retrieval, _ = self.article()
        for corrupt in ("offset", "duplicate", "quality", "span"):
            damaged = copy.deepcopy(retrieval)
            members = damaged["results"][0]["metadata"]["article_members"]
            if corrupt == "offset":
                members[1]["text_char_start"] += 1
            elif corrupt == "duplicate":
                members[1]["chunk_id"] = members[0]["chunk_id"]
            elif corrupt == "quality":
                members[1]["quality_status"] = "needs_review"
            else:
                members[1]["source_spans"] = [None]
            with self.subTest(corrupt=corrupt):
                result = build_evidence(damaged, self.pages, question=question, max_results=None)
                self.assertEqual(result["evidence"], [])
                self.assertEqual(result["rejected"][0]["reason"], "article_members_invalid")

    def test_article_generation_and_cache_are_one_call_not_clause_jobs(self):
        question, retrieval, evidence = self.article()
        sections = _required_sections(question, evidence)
        raw = json.dumps({"paragraphs": [section["header"] + " Nội dung kiểm thử định dạng." for section in sections]},
                         ensure_ascii=False)
        output = {"model": "legal-qwen35-4b-q4", "answer": raw, "usage": {}, "elapsed_seconds": 0}
        settings = {"model": "legal-qwen35-4b-q4", "timeout": 600, "context_limit": 8192}
        with tempfile.TemporaryDirectory() as directory, \
                patch("src.generation.detailed_pipeline.config", return_value=settings), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=500), \
                patch("src.generation.detailed_pipeline.generate", return_value=output) as generate:
            first = answer_from_retrieval(question, retrieval, self.pages, live=True, detailed=True,
                                          allow_broad_questions=True, answer_cache_dir=directory)
            second = answer_from_retrieval(question, retrieval, self.pages, live=True, detailed=True,
                                           allow_broad_questions=True, answer_cache_dir=directory)
        self.assertEqual(generate.call_count, 1)
        self.assertEqual(first["generation_requests"], 1)
        self.assertEqual(first["model_context_level"], "article")
        self.assertNotIn("assembly", first)
        self.assertEqual(len(first["claims"]), 8)
        self.assertTrue(first["coverage"]["answer_complete"])
        self.assertEqual(first["coverage"]["required_ids"], ["S1"])
        self.assertEqual(first["coverage"]["required_section_count"], 8)
        self.assertEqual(first["coverage"]["missing_requested_section_count"], 0)
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(second["generation_requests"], 0)
        self.assertEqual(first["claims"], second["claims"])

    def test_failed_article_does_not_count_one_source_as_seven_sections(self):
        from src.generation.qwen38_client import QwenClientError

        question, retrieval, _ = self.article()
        with patch("src.generation.detailed_pipeline.config", return_value={
                "model": "legal-qwen35-4b-q4", "timeout": 600, "context_limit": 8192}), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=500), \
                patch("src.generation.detailed_pipeline.generate", side_effect=QwenClientError("endpoint_timeout")):
            result = answer_from_retrieval(question, retrieval, self.pages, live=True, detailed=True,
                                          allow_broad_questions=True)
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertEqual(result["coverage"]["required_section_count"], 8)
        self.assertEqual(result["coverage"]["missing_requested_section_count"], 8)
