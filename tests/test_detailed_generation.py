"""All selected sources, lossless batches and detailed caching without model calls."""

import hashlib
import io
import json
import os
import tempfile
import unittest
import unicodedata
from pathlib import Path
from unittest.mock import Mock, patch

from src.generation.detailed_pipeline import (
    _checked, _context, _piece, _present_group_headings, _required_sections, _section_format_valid, plan_batches,
)
from src.generation.legal_answer import build_evidence, check_citations
from src.generation.legal_pipeline import answer_from_retrieval
from src.generation.qwen38_client import (
    CLAIMS_SCHEMA, QwenClientError, config, count_input_tokens, generate, request_body, response_grammar, response_schema,
)


ALIAS = "legal-qwen35-4b-q4"
ENV = {"RAG_QWEN_BASE_URL": "http://legal-qwen-local:8080/v1", "RAG_QWEN_MODEL": ALIAS,
       "RAG_QWEN_TIMEOUT_SECONDS": "120", "RAG_QWEN_CONTEXT_TOKENS": "4096"}


def raw_answer(choices, *, text="Giải thích theo các đoạn nguồn, giữ điều kiện của từng trường hợp."):
    return json.dumps({"claims": [{"text": text, "sources": [{"citation_id": code, "quote": quotes[0]}]}
                                  for code, quotes in choices.items()]}, ensure_ascii=False)


class DetailedGenerationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.source_path = Path(self.directory.name) / "source.pdf"
        self.source_path.write_bytes(b"frozen source")
        self.cache_path = Path(self.directory.name) / "cache.json"
        self.settings = {"model": ALIAS, "timeout": 600, "context_limit": 8192}

    def fixture(self, count=6, texts=None):
        texts = texts or [f"{index}. Nội dung nguồn thứ {index} có điều kiện riêng.\n" for index in range(1, count + 1)]
        items, cursor = [], 0
        file_row = {"file_id": "f1", "raw_relative_path": str(self.source_path),
                    "sha256": hashlib.sha256(b"frozen source").hexdigest()}
        for index, text in enumerate(texts, 1):
            chunk_id = f"chunk_{index}"
            items.append({"chunk_id": chunk_id, "metadata": {
                "chunk_id": chunk_id, "document_id": "law", "document_number": "31/2024/QH15",
                "title": "Luật Đất đai", "article_number": str(index), "clause": "1", "point": None,
                "source_unit_id": f"article_{index}", "chunk_type": "clause_candidate",
                "version_id": "source_original_unverified", "quality_status": "accepted",
                "article_legal_status": "unverified", "text": text, "source_files": [file_row],
                "source_spans": [{"file_id": "f1", "page_number": 1, "clean_char_start": cursor,
                                  "clean_char_end": cursor + len(text)}]}})
            cursor += len(text)
        retrieval = {"status": "ok", "results": items, "corpus_version": "frozen", "configuration": "B",
                     "filters": {"article_numbers": [], "clause": None, "document_numbers": ["31/2024/QH15"]}}
        pages = {("f1", 1): {"text": "".join(texts)}}
        return retrieval, pages

    def contexts(self, question, evidence):
        return [{"pieces": [_piece(source)], "context": _context(
            question, [_piece(source)], [], stage="part", counter=lambda *args, **kwargs: 100)}
                for source in evidence["evidence"]]

    def call(self, retrieval, pages, *, question="Giải thích quyền sử dụng đất.", **kwargs):
        return answer_from_retrieval(question, retrieval, pages, live=True,
                                     detailed=True, allow_broad_questions=True, **kwargs)

    def whole_article_fixture(self):
        retrieval, pages = self.fixture(texts=["Điều 45. Điều kiện theo nguồn.\n"] + [
            f"{index}. Điều kiện riêng của trường hợp {index} và ngoại lệ phải giữ đúng phạm vi.\n"
            for index in range(1, 9)])
        retrieval["filters"]["article_numbers"] = ["45"]
        for index, row in enumerate(retrieval["results"]):
            row["metadata"].update(article_number="45", clause=str(index) if index else None,
                                   chunk_type="clause_candidate" if index else "article_intro")
        return retrieval, pages

    @staticmethod
    def section_answer(choices, sections):
        return json.dumps({"claims": [
            {"text": section["header"] + " Điều kiện và ngoại lệ giữ đúng trường hợp trong khoản này.",
             "sources": [{"citation_id": section["citation_id"], "quote": choices[section["citation_id"]][0]}]}
            for section in sections]}, ensure_ascii=False)

    @staticmethod
    def paragraph_answer(sections):
        return json.dumps({"paragraphs": [
            section["header"] + " Điều kiện và ngoại lệ giữ đúng trường hợp trong khoản này."
            for section in sections]}, ensure_ascii=False)

    def test_whole_article_failed_clause_keeps_other_parts_and_never_caches(self):
        retrieval, pages = self.whole_article_fixture()
        question = "Giải thích toàn bộ Điều 45, nêu rõ ngoại lệ và căn cứ từng khoản."
        sections = _required_sections(question, build_evidence(retrieval, pages, max_results=None))

        def model(messages, **kwargs):
            self.assertNotIn("required_sections", kwargs)
            self.assertEqual(kwargs["claim_count"], 1)
            self.assertNotIn("S1", kwargs["source_quotes"])
            current = [section for section in sections if section["citation_id"] in kwargs["source_quotes"]]
            self.assertEqual(len(current), 1)
            self.assertEqual(kwargs["ordered_headers"], [current[0]["header"]])
            if "S5" in kwargs["source_quotes"]:
                raise QwenClientError("endpoint_timeout")
            return {"answer": self.paragraph_answer(current)}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=model), \
                patch("src.generation.detailed_pipeline._answer_cache_path", return_value=self.cache_path):
            result = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
        self.assertEqual(result["status"], "partial_review")
        self.assertFalse(result["coverage"]["source_processing_complete"])
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertEqual(result["coverage"]["required_ids"], [f"S{index}" for index in range(2, 10)])
        self.assertEqual(result["coverage"]["missing_requested_chunk_ids"], ["chunk_5"])
        self.assertEqual(len(result["review_parts"]), 7)
        self.assertEqual(result["generation_requests"], 8)
        self.assertNotIn("synthesis", result)
        self.assertFalse(self.cache_path.exists())

    def test_all_eight_clauses_complete_and_forged_partial_cache_is_rejected(self):
        retrieval, pages = self.whole_article_fixture()
        question = "Giải thích đầy đủ Điều 45 và căn cứ từng khoản."
        sections = _required_sections(question, build_evidence(retrieval, pages, max_results=None))

        def model(messages, **kwargs):
            current = [section for section in sections if section["citation_id"] in kwargs["source_quotes"]]
            return {"answer": self.paragraph_answer(current)}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=model) as generate_mock, \
                patch("src.generation.detailed_pipeline._answer_cache_path", return_value=self.cache_path):
            first = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
            second = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
            self.assertEqual(generate_mock.call_count, 8)
            record = json.loads(self.cache_path.read_text())
            envelope = json.loads(record["answer"])
            answer = json.loads(envelope["parts"][0])
            answer["paragraphs"] = []
            envelope["parts"][0] = json.dumps(answer, ensure_ascii=False)
            record["answer"] = json.dumps(envelope, ensure_ascii=False)
            self.cache_path.write_text(json.dumps(record, ensure_ascii=False))
            third = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
            record = json.loads(self.cache_path.read_text())
            envelope = json.loads(record["answer"])
            answer = json.loads(envelope["synthesis"])
            answer["paragraphs"].reverse()
            envelope["synthesis"] = json.dumps(answer, ensure_ascii=False)
            record["answer"] = json.dumps(envelope, ensure_ascii=False)
            self.cache_path.write_text(json.dumps(record, ensure_ascii=False))
            fourth = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
            self.assertEqual(generate_mock.call_count, 24)
        self.assertEqual(first["status"], "needs_human_review")
        self.assertTrue(first["coverage"]["answer_complete"])
        self.assertEqual(first["coverage"]["missing_requested_chunk_ids"], [])
        self.assertEqual(len(first["claims"]), 8)
        self.assertEqual(first["semantic_support"], "not_verified")
        self.assertEqual(first["citation_origin"], "assigned_from_requested_section")
        self.assertEqual(first["quote_origin"], "source_anchor")
        self.assertEqual(first["claims"][0]["text"], json.loads(self.paragraph_answer(sections))["paragraphs"][0])
        self.assertEqual([claim["sources"][0]["citation_id"] for claim in first["claims"]],
                         [f"S{index}" for index in range(2, 10)])
        self.assertIn('"paragraphs"', first["_diagnostics"][0]["raw_answer"])
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(third["answer_cache"], "invalid")
        self.assertEqual(third["generation_requests"], 8)
        self.assertEqual(fourth["answer_cache"], "invalid")
        self.assertEqual(fourth["generation_requests"], 8)
        self.assertEqual(first["assembly"]["strategy"], "ordered_model_sections")
        self.assertEqual(first["answer_output_token_budget"], 8192)
        self.assertNotIn("synthesis", first)

    def test_required_sections_use_metadata_and_exclude_narrow_requests(self):
        retrieval, pages = self.whole_article_fixture()
        evidence = build_evidence(retrieval, pages, max_results=None)
        sections = _required_sections("Giải thích toàn bộ Điều 45.", evidence)
        self.assertEqual(sections[0], {"citation_id": "S2", "header": "Khoản 1:"})
        self.assertEqual(sections[-1], {"citation_id": "S9", "header": "Khoản 8:"})
        for question in ("Giải thích Điều 45.", "Giải thích toàn bộ Điều 45 khoản 2.",
                         "Giải thích toàn bộ Điều 45 điểm a."):
            self.assertEqual(_required_sections(question, evidence), [])
        evidence["filters"]["clause"] = "2"
        self.assertEqual(_required_sections("Giải thích đầy đủ Điều 45.", evidence), [])
        evidence["filters"]["clause"] = None
        evidence["filters"]["article_numbers"] = []
        self.assertEqual(_required_sections("Giải thích toàn bộ Điều 45.", evidence), [])
        evidence["filters"]["article_numbers"] = ["71"]
        evidence["evidence"][1].update(article="71", clause="12", point="b")
        self.assertEqual(_required_sections("Nêu căn cứ từng khoản Điều 71.", evidence)[0]["header"],
                         "Khoản 12, điểm b:")

    def test_required_sections_stay_in_current_batch_and_deduplicate_split_source(self):
        retrieval, pages = self.whole_article_fixture()
        evidence = build_evidence(retrieval, pages, max_results=None)
        question = "Giải thích toàn bộ Điều 45."
        sections = _required_sections(question, evidence)
        source = evidence["evidence"][6]
        pieces = [_piece(source, 0, 20), _piece(source, 20)]
        context = _context(question, pieces, [], stage="part", counter=lambda *args, **kwargs: 200,
                           required_sections=sections)
        self.assertNotIn("required_sections", context)
        self.assertIn("Khoản 6: từ [S7]", context["messages"][0]["content"])
        self.assertNotIn("Khoản 1: từ [S2]", context["messages"][0]["content"])
        self.assertEqual([(row["char_start"], row["char_end"]) for row in pieces], [(0, 20), (20, len(source["text"]))])

    def test_whole_article_plans_eight_isolated_clauses_and_retains_all_nine_sources(self):
        retrieval, pages = self.whole_article_fixture()
        evidence = build_evidence(retrieval, pages, max_results=None)
        counter = Mock(return_value=200)
        batches, groups = plan_batches("Giải thích toàn bộ Điều 45.", evidence, counter=counter)
        self.assertEqual(groups, [])
        self.assertEqual(len(batches), 8)
        self.assertEqual(counter.call_count, 8)
        self.assertEqual([piece["citation_id"] for piece in batches[0]["pieces"]], ["S2", "S1"])
        for index, batch in enumerate(batches, 1):
            context = batch["context"]
            self.assertEqual(list(context["source_quotes"]), [f"S{index + 1}"])
            self.assertEqual(context["ordered_headers"], [f"Khoản {index}:"])
            self.assertEqual(context["claim_count"], 1)
            self.assertEqual(context["output_tokens"], 1024)
            self.assertIn(f"CHỈ giải thích Khoản {index}: từ [S{index + 1}]", context["messages"][0]["content"])
            self.assertIn("Phần mở đầu Điều là thông tin nền", context["messages"][0]["content"])
            self.assertNotIn("Giải thích toàn bộ Điều 45.", context["messages"][1]["content"])
        pieces = [piece for batch in batches for piece in batch["pieces"]]
        self.assertEqual(len(pieces), 9)
        for source in evidence["evidence"]:
            self.assertEqual([piece["text"] for piece in pieces if piece["citation_id"] == source["citation_id"]], [source["text"]])

    def test_oversized_whole_clause_uses_lossless_excerpt_fallback(self):
        retrieval, pages = self.whole_article_fixture()
        evidence = build_evidence(retrieval, pages, max_results=None)
        evidence["evidence"][1]["text"] = "Điều kiện và ngoại lệ phải giữ đầy đủ.\n" * 400
        batches, _ = plan_batches("Giải thích toàn bộ Điều 45.", evidence,
                                  counter=lambda messages, **kwargs: len(messages[1]["content"]))
        self.assertGreater(len(batches), 8)
        for source in evidence["evidence"]:
            pieces = [piece for batch in batches for piece in batch["pieces"] if piece["citation_id"] == source["citation_id"]]
            self.assertEqual("".join(piece["text"] for piece in pieces), source["text"])
            self.assertEqual(pieces[0]["char_start"], 0)
            self.assertEqual(pieces[-1]["char_end"], len(source["text"]))
        self.assertTrue(all(batch["context"]["fits_context"] for batch in batches))

    def test_regular_schema_still_requires_unique_ordered_sections_after_generation(self):
        retrieval, pages = self.whole_article_fixture()
        evidence = build_evidence(retrieval, pages, max_results=None)
        sections = _required_sections("Giải thích toàn bộ Điều 45.", evidence)
        choices = {row["citation_id"]: [row["text"].split()[0]] for row in evidence["evidence"]}
        answer = json.loads(self.section_answer(choices, sections))
        self.assertTrue(_section_format_valid(answer, sections, []))
        answer["claims"].reverse()
        self.assertFalse(_section_format_valid(answer, sections, []))
        answer["claims"] = [answer["claims"][0]] * len(sections)
        self.assertFalse(_section_format_valid(answer, sections, []))

    def test_compact_normalization_preserves_text_and_rejects_wrong_shape_or_anchor(self):
        retrieval, pages = self.whole_article_fixture()
        evidence = build_evidence(retrieval, pages, max_results=None)
        sections = _required_sections("Giải thích toàn bộ Điều 45.", evidence)[:1]
        pieces = [_piece(evidence["evidence"][1])]
        context = _context("Giải thích toàn bộ Điều 45.", pieces, [], stage="answer",
                           counter=lambda *args, **kwargs: 200, required_sections=sections)
        anchors = context["source_anchors"]
        text = 'Khoản 1: Giữ "ngoại lệ" đúng trường hợp; đường dẫn C:\\đất.\nGiữ điều kiện đầy đủ.'
        raw = json.dumps({"paragraphs": [text]}, ensure_ascii=False)
        checked = _checked(raw, evidence, pieces=pieces, source_anchors=anchors)
        self.assertEqual(checked["status"], "needs_human_review")
        self.assertEqual(checked["claims"][0]["text"].encode(), text.encode())
        self.assertEqual(checked["claims"][0]["sources"], [{"citation_id": "S2", "quote": anchors[0]["quote"]}])
        self.assertEqual(checked["citation_origin"], "assigned_from_requested_section")
        self.assertEqual(checked["quote_origin"], "source_anchor")
        self.assertEqual(checked["semantic_support"], "not_verified")
        invalid = [
            {"paragraphs": []}, {"paragraphs": [text, text]}, {"paragraphs": [None]},
            {"paragraphs": [""]}, {"paragraphs": ["Khoản 1:   "]}, {"paragraphs": ["Khoản 2: Nội dung."]},
            {"paragraphs": [text], "claims": []}, {"claims": []},
        ]
        raws = [json.dumps(value) for value in invalid] + [
            '{"paragraphs":' + json.dumps([text]) + ',"paragraphs":' + json.dumps([text]) + '}']
        for candidate in raws:
            with self.subTest(candidate=candidate):
                rejected = _checked(candidate, evidence, pieces=pieces, source_anchors=anchors)
                self.assertEqual(rejected["status"], "rejected")
                self.assertNotIn("claims", rejected)
        wrong_anchors = [{**anchors[0], "citation_id": "S9"}]
        self.assertEqual(_checked(raw, evidence, pieces=pieces, source_anchors=wrong_anchors)["status"], "rejected")
        wrong_quote = [{**anchors[0], "quote": "không tồn tại trong nguồn"}]
        self.assertEqual(_checked(raw, evidence, source_anchors=wrong_quote)["status"], "rejected")

    def test_per_clause_assembly_and_raw_cache_use_the_same_normalization(self):
        retrieval, pages = self.whole_article_fixture()
        question = "Giải thích toàn bộ Điều 45."
        evidence = build_evidence(retrieval, pages, max_results=None)
        sections = _required_sections(question, evidence)
        batches, _ = plan_batches(question, evidence, counter=lambda *args, **kwargs: 200)

        def model(messages, **kwargs):
            self.assertNotIn("Toàn bộ ghi chú", messages[1]["content"])
            current = [section for section in sections if section["citation_id"] in kwargs["source_quotes"]]
            return {"answer": self.paragraph_answer(current)}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.plan_batches", return_value=(batches, [])), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=model) as generate_mock, \
                patch("src.generation.detailed_pipeline._answer_cache_path", return_value=self.cache_path):
            first = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
            second = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
        self.assertEqual(generate_mock.call_count, 8)
        self.assertTrue(first["coverage"]["answer_complete"])
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(second["claims"], first["claims"])
        self.assertEqual(second["citation_check"]["quote_origin"], "source_anchor")
        record = json.loads(json.loads(self.cache_path.read_text())["answer"])
        self.assertEqual(set(json.loads(record["synthesis"])), {"paragraphs"})
        self.assertTrue(all(set(json.loads(raw)) == {"paragraphs"} for raw in record["parts"]))
    def test_explicit_whole_article_groups_keep_group_format_but_require_all_sources(self):
        retrieval, pages = self.whole_article_fixture()
        question = "Giải thích toàn bộ Điều 45 theo hai nhóm: quyền; nghĩa vụ."

        def model(messages, **kwargs):
            self.assertNotIn("required_sections", kwargs)
            self.assertNotIn("đúng một claim", messages[0]["content"])
            return {"answer": json.dumps({"claims": [{
                "text": "1. quyền:\nGiữ điều kiện.\n2. nghĩa vụ:\nGiữ ngoại lệ.",
                "sources": [{"citation_id": code, "quote": quotes[0]}
                            for code, quotes in kwargs["source_quotes"].items() if code in {"S2", "S3", "S4"}]}]})}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=model):
            result = self.call(retrieval, pages, question=question)
        self.assertEqual(result["status"], "partial_review")
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertEqual(result["coverage"]["missing_requested_chunk_ids"], [f"chunk_{index}" for index in range(5, 10)])

    def test_multiple_clause_contexts_cannot_autoassign_or_claim_full_assembly(self):
        retrieval, pages = self.whole_article_fixture()
        question = "Giải thích toàn bộ Điều 45."
        evidence = build_evidence(retrieval, pages, max_results=None)
        sections = _required_sections(question, evidence)
        batches = []
        for rows in (evidence["evidence"][:5], evidence["evidence"][5:]):
            pieces = [_piece(source) for source in rows]
            batches.append({"pieces": pieces, "context": _context(
                question, pieces, [], stage="part", counter=lambda *args, **kwargs: 200,
                required_sections=sections)})

        def model(messages, **kwargs):
            self.assertNotIn("ordered_headers", kwargs)
            current = [section for section in sections if section["citation_id"] in kwargs["source_quotes"]]
            return {"answer": self.section_answer(kwargs["source_quotes"], current)}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.plan_batches", return_value=(batches, [])), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=model) as generate_mock, \
                patch("src.generation.detailed_pipeline._answer_cache_path", return_value=self.cache_path):
            result = self.call(retrieval, pages, question=question, answer_cache_dir=self.directory.name)
        self.assertEqual(generate_mock.call_count, 2)
        self.assertEqual(result["status"], "partial_review")
        self.assertTrue(result["coverage"]["source_processing_complete"])
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertIn("chunk_9", result["coverage"]["cited_chunk_ids"])
        self.assertEqual(result["coverage"]["missing_requested_chunk_ids"], [])
        self.assertFalse(self.cache_path.exists())

    def test_all_citations_do_not_verify_exception_scope_or_override_required_headers(self):
        retrieval, pages = self.whole_article_fixture()
        question = "Giải thích toàn bộ Điều 45."
        sections = _required_sections(question, build_evidence(retrieval, pages, max_results=None))

        def model(messages, **kwargs):
            current = [section for section in sections if section["citation_id"] in kwargs["source_quotes"]]
            answer = json.loads(self.paragraph_answer(current))
            if "S2" in kwargs["source_quotes"]:
                answer["paragraphs"][0] = "Khoản 1: Ngoại lệ ở khoản 5 áp dụng cho mọi trường hợp ở khoản 1."
            return {"answer": json.dumps(answer)}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=model):
            result = self.call(retrieval, pages, question=question)
        self.assertEqual(result["status"], "needs_human_review")
        self.assertEqual(result["coverage"]["semantic_coverage"], "not_verified")
        self.assertEqual(result["citation_check"]["semantic_support"], "not_verified")

        def wrong_header(messages, **kwargs):
            return {"answer": json.dumps({"paragraphs": ["Giải thích chưa có tiêu đề."] * len(sections)})}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings), \
                patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200), \
                patch("src.generation.detailed_pipeline.generate", side_effect=wrong_header):
            result = self.call(retrieval, pages, question=question)
        self.assertEqual(result["status"], "retrieval_only")
        self.assertEqual(result["coverage"]["missing_requested_chunk_ids"], [f"chunk_{index}" for index in range(2, 10)])
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertFalse(result["coverage"]["format_verified"])

    def test_more_than_five_sources_are_validated_and_processed_with_global_ids(self):
        retrieval, pages = self.fixture()
        legacy = answer_from_retrieval("Giải thích quyền sử dụng đất.", retrieval, pages,
                                       allow_broad_questions=True)
        self.assertEqual(len(legacy["evidence"]), 5)
        callback = Mock()

        def model(messages, **kwargs):
            self.assertTrue(kwargs["detailed"])
            self.assertEqual(kwargs["output_tokens"], 4096)
            return {"answer": raw_answer(kwargs["source_quotes"]), "elapsed_seconds": 0.1,
                    "usage": {"prompt_tokens": 200, "completion_tokens": 100, "total_tokens": 300}}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings):
            with patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200):
                with patch("src.generation.detailed_pipeline.generate", side_effect=model) as generate_mock:
                    result = self.call(retrieval, pages, before_generate=callback)
        self.assertEqual(result["status"], "needs_human_review")
        self.assertEqual(len(result["evidence"]), 6)
        self.assertEqual(result["evidence"][-1]["citation_id"], "S6")
        self.assertEqual(len(result["claims"]), 6)
        self.assertEqual(result["coverage"]["processed_chunk_count"], 6)
        self.assertTrue(result["coverage"]["source_processing_complete"])
        self.assertEqual(result["coverage"]["semantic_coverage"], "not_verified")
        self.assertEqual(result["usage"]["total_tokens"], 300)
        self.assertIn("S6", result["citation_check"]["used_citations"])
        self.assertEqual(callback.call_args.args[0]["stage"], "source_batch")
        self.assertEqual(callback.call_args.args[0]["requested_output_tokens"], 4096)
        self.assertEqual(callback.call_args.args[0]["output_tokens"], 4096)
        self.assertIsNone(callback.call_args.args[0]["claim_count"])
        generate_mock.assert_called_once()

    def test_small_grouped_wide_and_long_inputs_request_budget_once(self):
        source = {"chunk_id": "first", "citation_id": "S1", "text": "Nội dung nguồn thứ nhất."}
        other = {"chunk_id": "second", "citation_id": "S2", "text": "Nội dung nguồn thứ hai."}
        cases = [
            ("Giải thích.", [_piece(source)], [], 1024),
            ("Giải thích.", [_piece(source)], ["quyền", "nghĩa vụ"], 2048),
            ("Giải thích.", [_piece(source), _piece(other)], [], 4096),
            ("Giải thích toàn bộ Điều 71.", [_piece(source)], [], 4096),
            ("Giải thích.", [_piece({**source, "text": "Nội dung và điều kiện. " * 100})], [], 4096),
        ]
        for question, pieces, groups, expected in cases:
            with self.subTest(expected=expected, question=question, groups=groups):
                counter = Mock(return_value=200)
                context = _context(question, pieces, groups, stage="answer", counter=counter)
                self.assertEqual(context["requested_output_tokens"], expected)
                self.assertEqual(context["output_tokens"], expected)
                self.assertTrue(context["fits_context"])
                self.assertEqual(counter.call_count, 1)
                self.assertEqual(counter.call_args.kwargs["output_tokens"], expected)

    def test_long_isolated_clause_gets_2048_without_global_answer_cap(self):
        source = {"chunk_id": "long-clause", "citation_id": "S7", "text": "Điều kiện và ngoại lệ riêng. " * 80}
        section = {"citation_id": "S7", "header": "Khoản 6:"}
        counter = Mock(return_value=600)
        context = _context("Giải thích toàn bộ Điều 71.", [_piece(source)], [], stage="part", counter=counter,
                           required_sections=[section])
        self.assertEqual(context["requested_output_tokens"], 2048)
        self.assertEqual(context["output_tokens"], 2048)
        self.assertEqual(context["claim_count"], 1)
        self.assertEqual(context["ordered_headers"], ["Khoản 6:"])
        self.assertEqual(counter.call_count, 1)
        self.assertTrue(context["fits_context"])

    def test_clamped_budget_is_recounted_only_once_and_never_claims_an_unsafe_fit(self):
        source = {"chunk_id": "first", "citation_id": "S1", "text": "Nội dung nguồn thứ nhất."}
        counter = Mock(side_effect=[7000, 7001])
        context = _context("Giải thích đầy đủ Điều 71.", [_piece(source)], [],
                           stage="answer", counter=counter, context_limit=8192)
        self.assertEqual(counter.call_count, 2)
        self.assertEqual([call.kwargs["output_tokens"] for call in counter.call_args_list], [4096, 1128])
        self.assertEqual(context["input_tokens"], 7001)
        self.assertEqual(context["output_tokens"], 1128)
        self.assertFalse(context["fits_context"])

    def test_oversized_chunk_is_split_losslessly_by_actual_count_with_offsets(self):
        text = "".join(f"Điều kiện {index} và ngoại lệ {index} phải được giữ.\n" for index in range(180)) + " \n"
        retrieval, pages = self.fixture(texts=[text])
        evidence = build_evidence(retrieval, pages, max_results=None)
        counter = lambda messages, **kwargs: len(messages[1]["content"])
        batches, _ = plan_batches("Giải thích đầy đủ.", evidence, counter=counter, context_limit=4096)
        pieces = [piece for batch in batches for piece in batch["pieces"]]
        self.assertGreater(len(pieces), 1)
        self.assertEqual("".join(piece["text"] for piece in pieces), text)
        self.assertEqual({piece["citation_id"] for piece in pieces}, {"S1"})
        cursor = 0
        for piece in pieces:
            self.assertEqual(piece["char_start"], cursor)
            self.assertEqual(piece["text"], text[cursor:piece["char_end"]])
            cursor = piece["char_end"]
        self.assertEqual(cursor, len(text))
        self.assertTrue(all(batch["context"]["input_tokens"] <= 3008 for batch in batches))
        self.assertTrue(all(batch["context"]["input_tokens"] + max(
            batch["context"]["output_tokens"], batch["context"]["estimated_output_tokens"]) + 64 <= 4096
                            for batch in batches))

    def test_source_rich_input_gets_more_output_and_estimated_work_can_force_batches(self):
        retrieval, pages = self.fixture(count=2)
        evidence = build_evidence(retrieval, pages, max_results=None)
        context = _context("Giải thích Điều 45.", [_piece(row) for row in evidence["evidence"]], [],
                           stage="answer", counter=lambda *args, **kwargs: 2033)
        self.assertGreater(context["output_tokens"], 1024)
        self.assertEqual(context["output_tokens"], 4096)
        self.assertEqual(context["estimated_output_tokens"], 1627)
        self.assertTrue(context["fits_context"])

        def counter(messages, **kwargs):
            return 2400 if "[S1]" in messages[1]["content"] and "[S2]" in messages[1]["content"] else 1200

        batches, _ = plan_batches("Giải thích đầy đủ.", evidence, counter=counter, context_limit=4096)
        self.assertEqual(len(batches), 2)
        self.assertEqual([item["chunk_id"] for batch in batches for item in batch["pieces"]],
                         ["chunk_1", "chunk_2"])
        self.assertTrue(all(batch["context"]["fits_context"] for batch in batches))
        self.assertEqual("".join(item["text"] for batch in batches for item in batch["pieces"]),
                         "".join(row["text"] for row in evidence["evidence"]))

    def test_batch_response_cannot_cite_another_batch_or_unseen_excerpt(self):
        retrieval, pages = self.fixture(count=2)
        evidence = build_evidence(retrieval, pages, max_results=None)
        source1, source2 = evidence["evidence"]
        wrong_batch = raw_answer({"S2": [source2["text"].strip()]})
        self.assertEqual(_checked(wrong_batch, evidence)["status"], "needs_human_review")
        self.assertEqual(_checked(wrong_batch, evidence, pieces=[_piece(source1)])["status"], "rejected")
        unseen = raw_answer({"S1": [source1["text"][-18:].strip()]})
        self.assertEqual(_checked(unseen, evidence, pieces=[_piece(source1, 0, 10)])["status"], "rejected")
        self.assertEqual(_checked(unseen, evidence, quote_options={"S1": [source1["text"][:10]]})["status"], "rejected")

    def test_failed_batch_keeps_all_sources_and_records_unprocessed_ids(self):
        retrieval, pages = self.fixture(count=2)
        evidence = build_evidence(retrieval, pages, max_results=None)
        batches = self.contexts("Giải thích quyền sử dụng đất.", evidence)
        replies = [{"answer": raw_answer(batches[0]["context"]["source_quotes"]), "elapsed_seconds": 0.1,
                    "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}},
                   QwenClientError("response_incomplete", raw_payload={
                       "usage": {"prompt_tokens": 2033, "completion_tokens": 1024, "total_tokens": 3057},
                       "choices": [{"message": {"content": "Bản nháp bị cắt, không được hiển thị."}}]})]
        callback = Mock()
        with patch("src.generation.detailed_pipeline.config", return_value=self.settings):
            with patch("src.generation.detailed_pipeline.plan_batches", return_value=(batches, [])):
                with patch("src.generation.detailed_pipeline._answer_cache_path", return_value=self.cache_path):
                    with patch("src.generation.detailed_pipeline.generate", side_effect=replies) as model:
                        result = self.call(retrieval, pages, answer_cache_dir=self.directory.name, before_generate=callback)
        self.assertEqual(result["status"], "partial_review")
        self.assertEqual(len(result["evidence"]), 2)
        self.assertEqual(result["coverage"]["processed_chunk_ids"], ["chunk_1"])
        self.assertEqual(result["coverage"]["failed_chunk_ids"], ["chunk_2"])
        self.assertEqual(result["coverage"]["unprocessed_chunk_ids"], ["chunk_2"])
        self.assertFalse(result["coverage"]["source_processing_complete"])
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertEqual(len(result["review_parts"]), 1)
        self.assertEqual(model.call_count, 2)
        self.assertEqual(callback.call_count, 2)
        self.assertFalse(self.cache_path.exists())
        self.assertEqual(result["usage"], {"prompt_tokens": 2133, "completion_tokens": 1074, "total_tokens": 3207})
        self.assertNotIn("Bản nháp bị cắt", str({key: value for key, value in result.items() if not key.startswith("_")}))

    def test_all_notes_over_budget_return_every_part_without_false_group_success(self):
        retrieval, pages = self.fixture(count=2)
        evidence = build_evidence(retrieval, pages, max_results=None)
        batches = self.contexts("Giải thích.", evidence)
        groups = ["quyền", "nghĩa vụ"]
        with patch("src.generation.detailed_pipeline.config", return_value=self.settings):
            with patch("src.generation.detailed_pipeline.plan_batches", return_value=(batches, groups)):
                with patch("src.generation.detailed_pipeline.count_input_tokens", return_value=8000):
                    with patch("src.generation.detailed_pipeline.generate", side_effect=lambda messages, **kwargs: {
                            "answer": raw_answer(kwargs["source_quotes"]), "elapsed_seconds": 0.1}) as model:
                        result = self.call(retrieval, pages, answer_cache_dir=self.directory.name)
        self.assertEqual(result["coverage_warning"], "all_notes_do_not_fit_synthesis")
        self.assertTrue(result["coverage"]["source_processing_complete"])
        self.assertFalse(result["coverage"]["answer_complete"])
        self.assertFalse(result["coverage"]["format_verified"])
        self.assertEqual(len(result["review_parts"]), 2)
        self.assertEqual(model.call_count, 2)
        self.assertFalse(self.cache_path.exists())

    def test_grouped_synthesis_cache_is_rechecked_and_source_gate_runs_first(self):
        retrieval, pages = self.fixture(count=2)
        evidence = build_evidence(retrieval, pages, max_results=None)
        batches = self.contexts("Giải thích.", evidence)
        groups = ["quyền", "nghĩa vụ"]

        def model(messages, **kwargs):
            if "Toàn bộ ghi chú" in messages[1]["content"]:
                text = ("Nhóm về quyền gồm các nội dung theo nguồn được cung cấp.\n"
                        "Nhóm nhu cầu về nghĩa vụ là giữ các điều kiện tương ứng.\nPhần khác: Nêu rõ giới hạn.")
                answer = json.loads(raw_answer(kwargs["source_quotes"]))
                sources = [claim["sources"][0] for claim in answer["claims"]]
                return {"answer": json.dumps({"claims": [{"text": text, "sources": sources}]}), "elapsed_seconds": 0.1}
            return {"answer": raw_answer(kwargs["source_quotes"]), "elapsed_seconds": 0.1}

        with patch("src.generation.detailed_pipeline.config", return_value=self.settings):
            with patch("src.generation.detailed_pipeline.plan_batches", return_value=(batches, groups)):
                with patch("src.generation.detailed_pipeline.count_input_tokens", return_value=200):
                    with patch("src.generation.detailed_pipeline._answer_cache_path", return_value=self.cache_path):
                        with patch("src.generation.detailed_pipeline.generate", side_effect=model) as generate_mock:
                            first = self.call(retrieval, pages, answer_cache_dir=self.directory.name)
                            second = self.call(retrieval, pages, answer_cache_dir=self.directory.name)
                            self.assertEqual(generate_mock.call_count, 3)
                            record = json.loads(self.cache_path.read_text())
                            contents = json.loads(record["answer"])
                            contents["synthesis"] = raw_answer({"S1": [batches[0]["context"]["source_quotes"]["S1"][0]]})
                            record["answer"] = json.dumps(contents)
                            self.cache_path.write_text(json.dumps(record))
                            third = self.call(retrieval, pages, answer_cache_dir=self.directory.name)
                            self.assertEqual(generate_mock.call_count, 6)
        self.assertEqual(first["status"], "needs_human_review")
        self.assertTrue(first["coverage"]["answer_complete"])
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(second["generation_requests"], 0)
        self.assertEqual(second["usage"], {})
        self.assertIn("2. nghĩa vụ:", second["review_draft"])
        self.assertEqual(third["answer_cache"], "invalid")
        self.assertEqual(third["generation_requests"], 3)
        self.source_path.write_bytes(b"changed")
        with patch("src.generation.detailed_pipeline._read_answer_cache") as read:
            with patch("src.generation.detailed_pipeline.generate") as generate_mock:
                blocked = self.call(retrieval, pages, answer_cache_dir=self.directory.name)
        self.assertEqual(blocked["generation_requests"], 0)
        self.assertEqual(blocked["gate_status"], "insufficient_evidence")
        read.assert_not_called()
        generate_mock.assert_not_called()

    def test_locator_detailed_validation_does_not_drop_other_selected_clauses(self):
        retrieval, pages = self.fixture(texts=["Điều 1. Nội dung nguồn\n"] + [
            f"{index}. Nội dung nguồn thứ {index} có điều kiện riêng.\n" for index in range(2, 7)])
        first = retrieval["results"][0]["metadata"]
        first["chunk_type"] = "article_intro"
        question = "Trong Luật Đất đai 31/2024/QH15, tìm điều nói về nội dung nguồn."
        evidence = build_evidence(retrieval, pages, question=question, max_results=None)
        self.assertEqual(len(evidence["evidence"]), 6)
        self.assertEqual(evidence["locator_matches"], 1)
        self.assertEqual(len(build_evidence(retrieval, pages, question=question)["evidence"]), 1)


class DetailedClientTests(unittest.TestCase):
    def test_context_ceiling_and_exact_claim_count_are_detailed_opt_ins(self):
        with patch.dict(os.environ, {**ENV, "RAG_QWEN_CONTEXT_TOKENS": "8192"}):
            self.assertEqual(config(detailed=True)["context_limit"], 8192)
            self.assertEqual(config()["timeout"], 120)
        with patch.dict(os.environ, {**ENV, "RAG_QWEN_CONTEXT_TOKENS": "8193"}):
            with self.assertRaisesRegex(QwenClientError, "invalid_local_configuration"):
                config(detailed=True)
        choices = {"S7": ["nguồn thứ bảy"]}
        ordinary = response_schema(choices, detailed=True)
        counted = response_schema(choices, detailed=True, claim_count=8)
        self.assertEqual((counted["properties"]["claims"]["minItems"], counted["properties"]["claims"]["maxItems"]), (8, 8))
        counted_item = counted["properties"]["claims"]["items"]
        ordinary_item = ordinary["properties"]["claims"]["items"]
        self.assertEqual(counted_item["properties"]["text"], ordinary_item["properties"]["text"])
        self.assertEqual(counted_item["properties"]["sources"]["items"], ordinary_item["properties"]["sources"]["items"])
        self.assertEqual((counted_item["properties"]["sources"]["minItems"],
                          counted_item["properties"]["sources"]["maxItems"]), (1, 1))
        self.assertNotIn("maxItems", ordinary_item["properties"]["sources"])
        self.assertNotIn("maxItems", ordinary["properties"]["claims"])
        for invalid in (True, False, 0, -1, 1.5, "8"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(QwenClientError, "invalid_claim_count"):
                response_schema(choices, detailed=True, claim_count=invalid)
        with self.assertRaisesRegex(QwenClientError, "invalid_claim_count"):
            response_schema(choices, claim_count=1)

    def test_single_clause_compact_body_fingerprints_header_and_source_mapping(self):
        choices = {"S1": ["phần mở đầu Điều"], "S2": ["nội dung khoản một"]}
        sections = [{"citation_id": "S2", "header": "Khoản 1:"}]
        pieces = [_piece({"citation_id": "S2", "chunk_id": "clause", "text": choices["S2"][0]}),
                  _piece({"citation_id": "S1", "chunk_id": "intro", "text": choices["S1"][0], "chunk_type": "article_intro"})]
        context = _context("Giải thích toàn bộ Điều 45.", pieces, [], stage="part",
                           counter=lambda *args, **kwargs: 200, required_sections=sections)
        with patch.dict(os.environ, ENV):
            body = request_body(context["messages"], output_tokens=context["output_tokens"],
                                source_quotes=context["source_quotes"], detailed=True, claim_count=context["claim_count"],
                                ordered_headers=context["ordered_headers"])
        schema = response_schema(context["source_quotes"], detailed=True, claim_count=1,
                                 ordered_headers=context["ordered_headers"])
        self.assertNotIn("response_format", body)
        self.assertNotIn("json_schema", body)
        self.assertNotIn("prefixItems", json.dumps(schema))
        self.assertEqual((schema["properties"]["paragraphs"]["minItems"], schema["properties"]["paragraphs"]["maxItems"]), (1, 1))
        self.assertEqual(schema["properties"]["paragraphs"]["items"], {"type": "string", "minLength": 1})
        self.assertIn("Khoản 1: từ [S2]", context["messages"][0]["content"])
        self.assertIn("[S1]", context["messages"][1]["content"])
        self.assertNotIn("claims", context["messages"][0]["content"])
        self.assertEqual([anchor["citation_id"] for anchor in context["source_anchors"]], ["S2"])
        self.assertEqual(context["requested_output_tokens"], 1024)
        self.assertEqual(context["response_schema_sha256"], hashlib.sha256(
            json.dumps(schema, ensure_ascii=False, sort_keys=True).encode()).hexdigest())
        self.assertEqual(body["grammar"], response_grammar(context["source_quotes"], detailed=True, claim_count=1,
                                                         ordered_headers=context["ordered_headers"]))
        self.assertEqual(context["response_grammar_sha256"], hashlib.sha256(body["grammar"].encode()).hexdigest())
        self.assertEqual(context["source_mapping_sha256"], hashlib.sha256(json.dumps(
            context["source_anchors"], ensure_ascii=False, sort_keys=True).encode()).hexdigest())
        self.assertNotIn("citation_id", body["grammar"])
        self.assertNotIn("quote", body["grammar"])

    def test_legacy_schema_and_default_budget_are_preserved_in_direct_transport(self):
        choices = {"S1": ["nguồn thứ nhất"]}
        messages = [{"role": "user", "content": "test"}]
        with patch.dict(os.environ, ENV):
            legacy = request_body(messages)
            self.assertEqual(legacy, {
                "model": ALIAS, "messages": messages, "max_tokens": 384, "temperature": 0,
                "chat_template_kwargs": {"enable_thinking": False}, "grammar": response_grammar()})
            for detailed in (False, True):
                implicit = request_body(messages, source_quotes=choices, detailed=detailed)
                self.assertEqual(implicit["grammar"], response_grammar(choices, detailed=detailed))
                self.assertNotIn("json_schema", implicit)
                self.assertEqual(implicit["max_tokens"], 384)

    def test_count_and_generate_use_identical_whole_article_schema(self):
        choices = {"S7": ["nguồn thứ bảy"]}
        sections = [{"citation_id": "S7", "header": "Khoản 6:"}]
        payloads = [{"status": "ok"}, {"data": [{"id": ALIAS}]}, {"input_tokens": 200},
                    {"status": "ok"}, {"data": [{"id": ALIAS}]},
                    {"model": ALIAS, "choices": [{"finish_reason": "stop", "message": {
                        "content": '{"paragraphs":["Khoản 6: Điều kiện theo nguồn."]}'}}]}]
        with patch.dict(os.environ, ENV), patch("urllib.request.urlopen", side_effect=[
                io.BytesIO(json.dumps(item).encode()) for item in payloads]) as call:
            context = _context("Giải thích toàn bộ Điều 71.", [_piece({
                "citation_id": "S7", "chunk_id": "chunk", "text": choices["S7"][0]})], [],
                stage="answer", counter=count_input_tokens, required_sections=sections)
            result = generate(context["messages"], output_tokens=context["output_tokens"],
                              source_quotes=context["source_quotes"], detailed=True, claim_count=context["claim_count"],
                              ordered_headers=context["ordered_headers"])
        posts = [entry for entry in call.call_args_list if entry.args[0].method == "POST"]
        self.assertEqual(posts[0].args[0].data, posts[1].args[0].data)
        native_grammar = json.loads(posts[0].args[0].data)["grammar"]
        self.assertEqual(native_grammar, response_grammar(choices, detailed=True, claim_count=1, ordered_headers=["Khoản 6:"]))
        self.assertEqual(json.loads(result["answer"]), {"paragraphs": ["Khoản 6: Điều kiện theo nguồn."]})
        self.assertEqual(result["raw_payload"]["choices"][0]["message"]["content"], result["answer"])
        self.assertNotIn("required_sections", context)

    def test_schema_and_budget_are_opt_in_and_support_six_sources(self):
        choices = {f"S{index}": [f"nguồn thứ {index}"] for index in range(1, 7)}
        schema = response_schema(choices, detailed=True)
        self.assertNotIn("maxItems", schema["properties"]["claims"])
        self.assertNotIn("maxItems", schema["properties"]["claims"]["items"]["properties"]["sources"])
        self.assertEqual(CLAIMS_SCHEMA["properties"]["claims"]["maxItems"], 3)
        with patch.dict(os.environ, ENV):
            self.assertEqual(config()["timeout"], 120)
            self.assertEqual(config(detailed=True)["timeout"], 600)
            with self.assertRaises(QwenClientError):
                request_body([{"role": "user", "content": "test"}], output_tokens=1024)
            body = request_body([{"role": "user", "content": "test"}], output_tokens=1024,
                                source_quotes=choices, detailed=True)
            self.assertEqual(request_body([{"role": "user", "content": "test"}], output_tokens=4096,
                                           source_quotes=choices, detailed=True)["max_tokens"], 4096)
            with self.assertRaises(QwenClientError):
                request_body([{"role": "user", "content": "test"}], output_tokens=4097, detailed=True)
        self.assertEqual(body["max_tokens"], 1024)
        evidence = {"evidence": [{"citation_id": code, "text": quotes[0]} for code, quotes in choices.items()]}
        self.assertEqual(check_citations(raw_answer(choices), evidence)["status"], "rejected")
        self.assertEqual(check_citations(raw_answer(choices), evidence, detailed=True)["status"], "needs_human_review")
        many_sources = {"claims": [{"text": "Một ý dựa trên nhiều nguồn.", "sources": [
            {"citation_id": code, "quote": quotes[0]} for code, quotes in choices.items()]}]}
        self.assertEqual(check_citations(many_sources, evidence)["status"], "rejected")
        self.assertEqual(check_citations(many_sources, evidence, detailed=True)["status"], "needs_human_review")

    def test_count_and_generation_have_identical_detailed_body_and_timeout(self):
        choices = {"S12": ["nguồn thứ mười hai"]}
        payloads = [{"status": "ok"}, {"data": [{"id": ALIAS}]}, {"input_tokens": 100},
                    {"status": "ok"}, {"data": [{"id": ALIAS}]},
                    {"model": ALIAS, "choices": [{"finish_reason": "stop", "message": {"content": raw_answer(choices)}}]}]
        with patch.dict(os.environ, ENV):
            with patch("urllib.request.urlopen", side_effect=[io.BytesIO(json.dumps(item).encode()) for item in payloads]) as call:
                count_input_tokens([{"role": "user", "content": "test"}], output_tokens=1024,
                                   source_quotes=choices, detailed=True)
                generate([{"role": "user", "content": "test"}], output_tokens=1024,
                         source_quotes=choices, detailed=True)
        posts = [entry for entry in call.call_args_list if entry.args[0].method == "POST"]
        self.assertEqual(posts[0].args[0].data, posts[1].args[0].data)
        self.assertEqual(posts[0].kwargs["timeout"], 10)
        self.assertEqual(posts[1].kwargs["timeout"], 600)

    def test_native_recount_matches_generated_body_for_larger_output_budget(self):
        source = {"chunk_id": "source", "citation_id": "S1", "text": "nguồn thứ nhất"}
        choices = {"S1": ["nguồn thứ nhất"]}
        payloads = [{"status": "ok"}, {"data": [{"id": ALIAS}]}, {"input_tokens": 2033},
                    {"status": "ok"}, {"data": [{"id": ALIAS}]}, {"input_tokens": 2033},
                    {"status": "ok"}, {"data": [{"id": ALIAS}]},
                    {"model": ALIAS, "choices": [{"finish_reason": "stop", "message": {"content": raw_answer(choices)}}]}]
        with patch.dict(os.environ, ENV):
            with patch("urllib.request.urlopen", side_effect=[io.BytesIO(json.dumps(item).encode()) for item in payloads]) as call:
                context = _context("Giải thích đầy đủ.", [_piece(source)], [], stage="answer", counter=count_input_tokens,
                                   context_limit=4096)
                generate(context["messages"], output_tokens=context["output_tokens"],
                         source_quotes=context["source_quotes"], detailed=True)
        posts = [entry for entry in call.call_args_list if entry.args[0].method == "POST"]
        self.assertEqual(json.loads(posts[0].args[0].data)["max_tokens"], 4096)
        self.assertEqual(json.loads(posts[1].args[0].data)["max_tokens"], 1999)
        self.assertEqual(posts[1].args[0].data, posts[2].args[0].data)
        self.assertEqual(context["input_tokens"] + context["output_tokens"] + 64, 4096)


class DetailedPresentationTests(unittest.TestCase):
    def setUp(self):
        self.groups = ["đi lại", "cấp thoát nước và canh tác", "hạ tầng kỹ thuật"]
        source = ("1. Quyền đối với thửa đất liền kề bao gồm quyền về lối đi; cấp nước, thoát\n"
                  "nước; tưới nước, tiêu nước trong canh tác; cấp khí ga; lắp đường dây tải điện,\n"
                  "thông tin liên lạc và các nhu cầu cần thiết khác theo quy định của pháp luật.\n")
        self.evidence = {"evidence": [{"citation_id": "S2", "text": source}]}
        self.texts = [
            "Theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề bao gồm quyền về lối đi, "
            "cấp nước và thoát nước, tưới nước và tiêu nước trong canh tác, cấp khí ga, lắp đường dây tải điện, "
            "thông tin liên lạc và các nhu cầu cần thiết khác theo quy định của pháp luật.",
            "Nhóm nhu cầu về đi lại được quy định là quyền về lối đi.",
            "Nhóm nhu cầu về cấp thoát nước và canh tác bao gồm: cấp nước, thoát nước; tưới nước, tiêu nước trong canh tác.",
            "Nhóm nhu cầu về hạ tầng kỹ thuật bao gồm: cấp khí ga; lắp đường dây tải điện, thông tin liên lạc.",
            "Ngoài các nhu cầu cụ thể nêu trên, khoản 1 Điều 29 còn quy định các nhu cầu cần thiết khác theo quy định của pháp luật.",
        ]

    def raw(self, texts):
        return json.dumps({"claims": [{"text": text, "sources": [
            {"citation_id": "S2", "quote": "1. Quyền đối với thửa đất liền kề"}]} for text in texts]}, ensure_ascii=False)

    def test_actual_five_claim_answer_gets_headings_without_rewriting_paragraphs_or_quotes(self):
        raw = self.raw(self.texts)
        self.assertEqual(check_citations(raw, self.evidence, answer_groups=self.groups, detailed=True)["status"], "rejected")
        adapted = json.loads(_present_group_headings(raw, self.groups))
        original = json.loads(raw)
        for index, claim in enumerate(adapted["claims"]):
            expected = self.texts[index]
            if 1 <= index <= 3:
                expected = f"{index}. {self.groups[index - 1]}:\n" + expected
            self.assertEqual(claim["text"].encode("utf-8"), expected.encode("utf-8"))
            self.assertEqual(claim["sources"], original["claims"][index]["sources"])
        checked = _checked(raw, self.evidence, self.groups)
        self.assertEqual(checked["status"], "needs_human_review")
        self.assertIn(self.texts[-1], checked["rendered_answer"])
        self.assertEqual(_present_group_headings(raw, []), raw)
        decomposed = [unicodedata.normalize("NFD", text.upper()) for text in self.texts[1:4]]
        adapted = _checked(self.raw(decomposed), self.evidence, self.groups)
        self.assertEqual(adapted["status"], "needs_human_review")
        for original, claim in zip(decomposed, adapted["claims"]):
            self.assertTrue(claim["text"].encode("utf-8").endswith(original.encode("utf-8")))

    def test_flat_missing_duplicate_ambiguous_and_inline_mentions_are_not_inferred(self):
        cases = [
            ([self.texts[0]], self.groups),
            ([self.texts[1], self.texts[2]], self.groups),
            ([self.texts[1], self.texts[1], self.texts[2], self.texts[3]], self.groups),
            (["Đây là phần giải thích. " + text for text in self.texts[1:4]], self.groups),
            (["Nhóm về nước được gồm một trường hợp."], ["nước", "nước được"]),
        ]
        for texts, groups in cases:
            with self.subTest(texts=texts):
                self.assertEqual(_checked(self.raw(texts), self.evidence, groups)["status"], "rejected")
        already_structured = self.raw([
            f"{index}. {label}:\n{paragraph}" for index, (label, paragraph) in enumerate(
                zip(self.groups, self.texts[1:4]), 1)])
        self.assertEqual(_checked(already_structured, self.evidence, self.groups)["claims"],
                         json.loads(already_structured)["claims"])


if __name__ == "__main__":
    unittest.main()
