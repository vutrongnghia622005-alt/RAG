"""Exercise user-visible fallbacks without contacting a model."""

import unittest
import json
import tempfile
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from src.generation.legal_pipeline import _answer_cache_path, answer_from_retrieval, public_result
from src.generation.qwen38_client import QwenClientError


class PipelineTests(unittest.TestCase):
    def evidence(self):
        return {"status": "ok", "reason": None, "corpus_version": "frozen", "configuration": "B",
                "filters": {"article_numbers": ["5"], "clause": "1"}, "question": "Khoản 1 Điều 5?",
                "evidence": [{"citation_id": "S1", "chunk_id": "c1", "article": "5", "clause": "1",
                              "chunk_type": "clause_candidate", "point": None,
                              "article_legal_status": "unverified", "text": "Nguồn đã duyệt."}],
                "rejected": [], "missing_groups": [], "required_groups_checked": False}

    def run_answer(self, **kwargs):
        with patch("src.generation.legal_pipeline.build_evidence", return_value=self.evidence()):
            with patch("src.generation.legal_pipeline.config", return_value={"model": "local", "context_limit": 4096}):
                return answer_from_retrieval("Khoản 1 Điều 5?", {}, {}, live=True, **kwargs)

    def test_blocked_query_does_not_count_tokens_or_generate(self):
        evidence = self.evidence()
        evidence["status"] = "temporal_verification_required"
        with patch("src.generation.legal_pipeline.build_evidence", return_value=evidence):
            with patch("src.generation.legal_pipeline.prepare_context") as context:
                with patch("src.generation.legal_pipeline.generate") as generate:
                    result = answer_from_retrieval("Hiện nay?", {}, {}, live=True)
        self.assertEqual(result["generation_requests"], 0)
        context.assert_not_called()
        generate.assert_not_called()

    def test_over_budget_keeps_full_excerpts_without_generation(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value={
                "status": "retrieval_only", "reason": "context_token_budget_exceeded", "input_tokens": 3649}):
            with patch("src.generation.legal_pipeline.generate") as generate:
                result = self.run_answer()
        self.assertEqual(result["status"], "retrieval_only")
        self.assertEqual(result["generation_requests"], 0)
        self.assertEqual(result["evidence"][0]["text"], "Nguồn đã duyệt.")
        generate.assert_not_called()

    def test_timeout_keeps_private_debug_and_public_sources(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value={
                "status": "answerable", "input_tokens": 100, "messages": [],
                "output_tokens": 384, "context_sha256": "hash"}):
            with patch("src.generation.legal_pipeline.generate", side_effect=QwenClientError("endpoint_timeout")):
                result = self.run_answer()
        self.assertEqual(result["status"], "retrieval_only")
        self.assertEqual(result["reason"], "endpoint_timeout")
        self.assertEqual(result["generation_requests"], 1)
        self.assertIn("generation_request_total", result["elapsed_seconds"])
        self.assertGreaterEqual(result["elapsed_seconds"]["generation_request_total"], 0)
        self.assertNotIn("_diagnostics", public_result(result))

    def test_bad_citation_draft_is_not_public(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value={
                "status": "answerable", "input_tokens": 100, "messages": [],
                "output_tokens": 384, "context_sha256": "hash"}):
            with patch("src.generation.legal_pipeline.generate", return_value={
                    "answer": '{"claims":[{"text":"Bịa", "sources":[{"citation_id":"S9", "quote":"sai"}]}]}',
                    "elapsed_seconds": 0.01}):
                result = self.run_answer()
        self.assertEqual(result["status"], "retrieval_only")
        self.assertNotIn("review_draft", public_result(result))
        self.assertNotIn("Bịa", str(public_result(result)))
        self.assertIn("Bịa", str(result["_diagnostics"]))

    def test_broad_mode_calls_generation_with_limited_scope_but_default_does_not(self):
        question = "Người sử dụng đất có quyền gì?"
        evidence = self.evidence()
        evidence.update({"question": question, "filters": {"article_numbers": [], "clause": None}})
        evidence["evidence"][0].update({"document_number": "31/2024/QH15", "title": "Luật Đất đai",
                                        "version_id": "source_original_unverified", "source_spans": []})
        draft = {"claims": [{"text": "Theo đoạn nguồn được cung cấp.", "sources": [
            {"citation_id": "S1", "quote": "Nguồn đã duyệt."}]}]}
        with patch("src.generation.legal_pipeline.build_evidence", return_value=evidence):
            with patch("src.generation.legal_pipeline.config", return_value={"model": "local", "context_limit": 4096}):
                with patch("src.generation.qwen38_client.count_input_tokens", return_value=100) as count:
                    with patch("src.generation.legal_pipeline.generate", return_value={
                            "answer": json.dumps(draft), "elapsed_seconds": 0.01}) as generate:
                        strict = answer_from_retrieval(question, {}, {}, live=True)
                        count.assert_not_called()
                        generate.assert_not_called()
                        broad = answer_from_retrieval(question, {}, {}, live=True, allow_broad_questions=True)
        self.assertEqual(strict["gate_status"], "insufficient_evidence")
        self.assertNotIn("answer_scope", strict)
        self.assertEqual(broad["status"], "needs_human_review")
        self.assertEqual(broad["generation_requests"], 1)
        self.assertEqual(broad["answer_scope"], "retrieved_sources_only")
        self.assertIs(broad["coverage_verified"], False)
        self.assertIn("phạm vi nguồn còn hạn chế", generate.call_args.args[0][0]["content"])

    def test_broad_mode_never_opens_invalid_or_specific_missing_evidence(self):
        cases = [("Quyền sử dụng đất?", {"rejected": [{"reason": "source_or_text_invalid"}]}),
                 ("Quyền sử dụng đất?", {"status": "temporal_verification_required"}),
                 ("Quyền sử dụng đất?", {"missing_groups": [["missing"]]}),
                 ("Khoản 2 Điều 5?", {"filters": {"article_numbers": ["5"], "clause": "2"}}),
                 ("Điểm b khoản 1 Điều 5?", {}),
                 ("Điều 6?", {"filters": {"article_numbers": ["6"], "clause": None}}),
                 ("Khoản 1, 2 Điều 5?", {})]
        for question, changes in cases:
            with self.subTest(question=question, changes=changes):
                evidence = deepcopy(self.evidence())
                evidence.update({"question": question, **changes})
                with patch("src.generation.legal_pipeline.build_evidence", return_value=evidence):
                    with patch("src.generation.legal_pipeline.prepare_context") as context:
                        with patch("src.generation.legal_pipeline.generate") as generate:
                            result = answer_from_retrieval(question, {}, {}, live=True,
                                                           allow_broad_questions=True)
                self.assertEqual(result["generation_requests"], 0)
                self.assertNotIn("answer_scope", result)
                context.assert_not_called()
                generate.assert_not_called()


class AnswerCacheTests(unittest.TestCase):
    evidence = PipelineTests.evidence
    run_answer = PipelineTests.run_answer

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.cache_path = Path(self.directory.name) / "cache-key.json"
        self.context = {"status": "answerable", "input_tokens": 100, "messages": [],
                        "output_tokens": 384, "context_sha256": "hash"}
        self.answer = json.dumps({"claims": [{"text": "Theo nguồn.", "sources": [
            {"citation_id": "S1", "quote": "Nguồn đã duyệt."}]}]})

    def test_success_cache_hit_rechecks_sources_and_never_generates(self):
        callback = unittest.mock.Mock()
        with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context) as context:
            with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                with patch("src.generation.legal_pipeline.generate", return_value={
                        "answer": self.answer, "elapsed_seconds": 0.01}) as generate:
                    first = self.run_answer(answer_cache_dir=self.directory.name, before_generate=callback,
                                            question_id="first")
                    second = self.run_answer(answer_cache_dir=self.directory.name, before_generate=callback,
                                             question_id="second")
        self.assertEqual(first["answer_cache"], "miss")
        self.assertEqual(first["generation_requests"], 1)
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(second["generation_requests"], 0)
        self.assertEqual(second["elapsed_seconds"]["generation"], 0)
        self.assertEqual(second["usage"], {})
        self.assertEqual(second["question_id"], "second")
        self.assertEqual(second["review_draft"], first["review_draft"])
        self.assertEqual(context.call_count, 2)
        generate.assert_called_once()
        callback.assert_called_once()
        record = json.loads(self.cache_path.read_text())
        self.assertEqual(set(record), {"policy_version", "key", "answer"})
        self.assertEqual(list(Path(self.directory.name).iterdir()), [self.cache_path])
        evidence = self.evidence()
        evidence["rejected"] = [{"reason": "source_or_text_invalid"}]
        with patch("src.generation.legal_pipeline.build_evidence", return_value=evidence):
            with patch("src.generation.legal_pipeline._read_answer_cache") as read:
                with patch("src.generation.legal_pipeline.generate") as generate:
                    blocked = answer_from_retrieval("Khoản 1 Điều 5?", {}, {}, live=True,
                                                    answer_cache_dir=self.directory.name)
        self.assertEqual(blocked["generation_requests"], 0)
        read.assert_not_called()
        generate.assert_not_called()

    def test_context_model_index_and_budget_changes_make_different_keys(self):
        runtime = {"api_alias": "local", "gguf_sha256": "weights-a", "gguf_revision": "revision-a",
                   "server_image": "image-a", "application_image_id": "app-a"}
        result = {"runtime": runtime, "index_manifest_sha256": "index-a"}
        settings = {"model": "local", "context_limit": 4096}
        base = _answer_cache_path(self.directory.name, result, self.context, settings)
        alternatives = [
            (result, {**self.context, "context_sha256": "other-context"}, settings),
            ({**result, "runtime": {**runtime, "gguf_sha256": "weights-b"}}, self.context, settings),
            ({**result, "runtime": {**runtime, "server_image": "image-b"}}, self.context, settings),
            ({**result, "index_manifest_sha256": "index-b"}, self.context, settings),
            (result, {**self.context, "output_tokens": 383}, settings),
            (result, self.context, {**settings, "context_limit": 2048})]
        for metadata, context, configuration in alternatives:
            self.assertNotEqual(_answer_cache_path(self.directory.name, metadata, context, configuration), base)
        self.assertIsNone(_answer_cache_path(self.directory.name, {}, self.context, settings))
        constrained = {**self.context, "response_schema_sha256": "schema-a", "source_quote_policy_version": 1}
        constrained_key = _answer_cache_path(self.directory.name, result, constrained, settings)
        self.assertNotEqual(constrained_key, base)
        self.assertNotEqual(_answer_cache_path(self.directory.name, result, {
            **constrained, "response_schema_sha256": "schema-b"}, settings), constrained_key)
        self.assertNotEqual(_answer_cache_path(self.directory.name, result, {
            **constrained, "source_quote_policy_version": 2}, settings), constrained_key)
        broad_result = {**result, "answer_scope": "retrieved_sources_only"}
        self.assertNotEqual(_answer_cache_path(self.directory.name, broad_result, constrained, settings),
                           constrained_key)
        self.assertEqual(_answer_cache_path(self.directory.name, result, self.context, settings), base)

    def test_corrupt_or_citation_invalid_cached_answer_is_not_served(self):
        bad = json.dumps({"claims": [{"text": "Sai nguồn.", "sources": [
            {"citation_id": "S9", "quote": "sai"}]}]})
        for contents in ("not JSON", json.dumps({"policy_version": 1, "key": self.cache_path.stem, "answer": bad})):
            with self.subTest(contents=contents):
                self.cache_path.write_text(contents)
                with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
                    with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                        with patch("src.generation.legal_pipeline.generate", side_effect=QwenClientError("endpoint_timeout")) as generate:
                            result = self.run_answer(answer_cache_dir=self.directory.name)
                self.assertEqual(result["answer_cache"], "invalid")
                self.assertEqual(result["status"], "retrieval_only")
                self.assertNotIn("review_draft", public_result(result))
                self.assertNotIn("Sai nguồn", str(public_result(result)))
                generate.assert_called_once()

    def test_bad_generated_answer_is_never_cached(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
            with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                with patch("src.generation.legal_pipeline.generate", return_value={
                        "answer": "invalid answer", "elapsed_seconds": 0.01}):
                    result = self.run_answer(answer_cache_dir=self.directory.name)
        self.assertEqual(result["status"], "retrieval_only")
        self.assertFalse(self.cache_path.exists())

    def test_deep_json_cache_and_nested_answer_regenerate_once(self):
        nested_json = "[" * 1500 + "0" + "]" * 1500
        contents = (nested_json, json.dumps({"policy_version": 1, "key": self.cache_path.stem,
                                            "answer": nested_json}))
        for corrupted in contents:
            with self.subTest(corrupted=corrupted[:80]):
                self.cache_path.write_text(corrupted)
                with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
                    with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                        with patch("src.generation.legal_pipeline.generate", return_value={
                                "answer": self.answer, "elapsed_seconds": 0.01}) as generate:
                            result = self.run_answer(answer_cache_dir=self.directory.name)
                self.assertEqual(result["answer_cache"], "invalid")
                self.assertEqual(result["status"], "needs_human_review")
                self.assertEqual(result["generation_requests"], 1)
                self.assertEqual(json.loads(self.cache_path.read_text())["answer"], self.answer)
                generate.assert_called_once()

    def test_cache_write_failure_keeps_valid_fresh_answer(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
            with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                with patch("src.generation.legal_pipeline.generate", return_value={
                        "answer": self.answer, "elapsed_seconds": 0.01}):
                    with patch("src.generation.legal_pipeline.os.replace", side_effect=PermissionError()):
                        result = self.run_answer(answer_cache_dir=self.directory.name)
        self.assertEqual(result["status"], "needs_human_review")
        self.assertEqual(result["answer_cache_write"], "failed")
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])

    def test_cache_encoding_failure_keeps_valid_fresh_answer(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
            with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                with patch("src.generation.legal_pipeline.generate", return_value={
                        "answer": self.answer, "elapsed_seconds": 0.01}):
                    error = UnicodeEncodeError("utf-8", "bad", 0, 1, "encoding failed")
                    with patch("src.generation.legal_pipeline.json.dump", side_effect=error):
                        result = self.run_answer(answer_cache_dir=self.directory.name)
        self.assertEqual(result["status"], "needs_human_review")
        self.assertEqual(result["answer_cache_write"], "failed")
        self.assertIn("review_draft", result)
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])

    def test_context_budget_is_checked_before_cache_lookup(self):
        with patch("src.generation.legal_pipeline.prepare_context", return_value={
                "status": "retrieval_only", "reason": "context_token_budget_exceeded", "input_tokens": 3649}):
            with patch("src.generation.legal_pipeline._read_answer_cache") as read:
                with patch("src.generation.legal_pipeline.generate") as generate:
                    result = self.run_answer(answer_cache_dir=self.directory.name)
        self.assertEqual(result["status"], "retrieval_only")
        self.assertEqual(result["generation_requests"], 0)
        read.assert_not_called()
        generate.assert_not_called()

    def test_pipeline_forwards_quote_contract_only_when_context_provides_it(self):
        for constrained in (False, True):
            with self.subTest(constrained=constrained):
                context = dict(self.context)
                if constrained:
                    context.update({"source_quotes": {"S1": ["Nguồn đã duyệt."]},
                                    "response_schema_sha256": "schema", "source_quote_policy_version": 1})
                with patch("src.generation.legal_pipeline.prepare_context", return_value=context):
                    with patch("src.generation.legal_pipeline.generate", return_value={
                            "answer": self.answer, "elapsed_seconds": 0.01}) as generate:
                        result = self.run_answer()
                self.assertEqual(result["status"], "needs_human_review")
                self.assertEqual("source_quotes" in generate.call_args.kwargs, constrained)
                if constrained:
                    self.assertEqual(generate.call_args.kwargs["source_quotes"], context["source_quotes"])
                    self.assertEqual(result["response_schema_sha256"], "schema")

    def test_intro_only_broad_draft_stays_visible_with_warning_but_is_not_cached(self):
        evidence = self.evidence()
        evidence.update({"question": "Quyền sử dụng đất?", "filters": {"article_numbers": [], "clause": None}})
        evidence["evidence"].append({**deepcopy(evidence["evidence"][0]), "citation_id": "S2",
                                     "chunk_id": "intro", "chunk_type": "article_intro",
                                     "text": "Điều 5. Quyền sử dụng đất."})
        answer = json.dumps({"claims": [{"text": "Bản nháp chỉ dẫn tiêu đề.", "sources": [
            {"citation_id": "S2", "quote": "Quyền sử dụng đất."}]}]})
        with patch("src.generation.legal_pipeline.build_evidence", return_value=evidence):
            with patch("src.generation.legal_pipeline.config", return_value={"model": "local", "context_limit": 4096}):
                with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
                    with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                        with patch("src.generation.legal_pipeline.generate", return_value={
                                "answer": answer, "elapsed_seconds": 0.01}) as generate:
                            result = answer_from_retrieval(evidence["question"], {}, {}, live=True,
                                                           allow_broad_questions=True,
                                                           answer_cache_dir=self.directory.name)
        self.assertEqual(result["status"], "needs_human_review")
        self.assertEqual(result["coverage_warning"], "article_intro_only")
        self.assertIn("review_draft", public_result(result))
        self.assertFalse(self.cache_path.exists())
        generate.assert_called_once()

    def test_cached_intro_broad_draft_regenerates_once_and_substantive_draft_can_hit(self):
        evidence = self.evidence()
        evidence.update({"question": "Quyền sử dụng đất?", "filters": {"article_numbers": [], "clause": None}})
        evidence["evidence"].append({**deepcopy(evidence["evidence"][0]), "citation_id": "S2",
                                     "chunk_id": "intro", "chunk_type": "article_intro",
                                     "text": "Điều 5. Quyền sử dụng đất."})
        intro_answer = json.dumps({"claims": [{"text": "Chỉ có tiêu đề.", "sources": [
            {"citation_id": "S2", "quote": "Quyền sử dụng đất."}]}]})
        self.cache_path.write_text(json.dumps({"policy_version": 1, "key": self.cache_path.stem,
                                               "answer": intro_answer}))
        with patch("src.generation.legal_pipeline.build_evidence", return_value=evidence):
            with patch("src.generation.legal_pipeline.config", return_value={"model": "local", "context_limit": 4096}):
                with patch("src.generation.legal_pipeline.prepare_context", return_value=self.context):
                    with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                        with patch("src.generation.legal_pipeline.generate", return_value={
                                "answer": self.answer, "elapsed_seconds": 0.01}) as generate:
                            first = answer_from_retrieval(evidence["question"], {}, {}, live=True,
                                                          allow_broad_questions=True, answer_cache_dir=self.directory.name)
                            second = answer_from_retrieval(evidence["question"], {}, {}, live=True,
                                                           allow_broad_questions=True, answer_cache_dir=self.directory.name)
        self.assertEqual(first["answer_cache"], "invalid")
        self.assertEqual(first["generation_requests"], 1)
        self.assertNotIn("coverage_warning", first)
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(second["generation_requests"], 0)
        self.assertEqual(second["status"], "needs_human_review")
        generate.assert_called_once()

    def test_group_format_failure_has_own_reason_and_is_never_cached(self):
        context = {**self.context, "answer_groups": ["đi lại", "nước", "hạ tầng"]}
        bad_citation = json.loads(self.answer)
        bad_citation["claims"][0]["sources"][0]["quote"] = "Sai trích đoạn."
        for answer, reason in ((self.answer, "answer_format_failed"),
                               (json.dumps(bad_citation), "citation_check_failed")):
            with self.subTest(reason=reason):
                with patch("src.generation.legal_pipeline.prepare_context", return_value=context):
                    with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                        with patch("src.generation.legal_pipeline.generate", return_value={
                                "answer": answer, "elapsed_seconds": 0.01}):
                            result = self.run_answer(answer_cache_dir=self.directory.name)
                self.assertEqual(result["status"], "retrieval_only")
                self.assertEqual(result["reason"], reason)
                self.assertEqual(result["answer_groups"], context["answer_groups"])
                self.assertNotIn("review_draft", public_result(result))
                self.assertFalse(self.cache_path.exists())

    def test_cached_flat_groups_regenerate_once_then_correct_groups_hit(self):
        context = {**self.context, "answer_groups": ["đi lại", "nước", "hạ tầng"]}
        self.cache_path.write_text(json.dumps({"policy_version": 1, "key": self.cache_path.stem,
                                               "answer": self.answer}))
        grouped = json.loads(self.answer)
        grouped["claims"][0]["text"] = (
            "1. Đi lại: Quyền về lối đi.\n2. Nước: Cấp nước, thoát nước.\n"
            "3. Hạ tầng: Cấp khí ga.\nPhần khác: Theo nguồn được cung cấp.")
        with patch("src.generation.legal_pipeline.prepare_context", return_value=context):
            with patch("src.generation.legal_pipeline._answer_cache_path", return_value=self.cache_path):
                with patch("src.generation.legal_pipeline.generate", return_value={
                        "answer": json.dumps(grouped), "elapsed_seconds": 0.01}) as generate:
                    first = self.run_answer(answer_cache_dir=self.directory.name)
                    second = self.run_answer(answer_cache_dir=self.directory.name)
        self.assertEqual(first["status"], "needs_human_review")
        self.assertEqual(first["answer_cache"], "invalid")
        self.assertEqual(first["generation_requests"], 1)
        self.assertEqual(second["status"], "needs_human_review")
        self.assertEqual(second["answer_cache"], "hit")
        self.assertEqual(second["generation_requests"], 0)
        self.assertIn("2. Nước:", second["review_draft"])
        generate.assert_called_once()


if __name__ == "__main__":
    unittest.main()
