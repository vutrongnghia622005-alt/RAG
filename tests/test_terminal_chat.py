"""Terminal behavior must preserve audited output and never display rejected drafts."""

import contextlib
import io
import json
import unittest
import unicodedata
from types import SimpleNamespace
from unittest.mock import patch

from scripts.chat_legal import main, render_answer


class TerminalChatTests(unittest.TestCase):
    def source(self):
        return {"citation_id": "S1", "document_number": "31/2024/QH15", "title": "Luật Đất đai",
                "article": "5", "clause": "1", "text": "1. Đúng mục đích sử dụng đất.",
                "source_spans": [{"source_file": "data/raw/source.pdf", "page": 8}]}

    def test_rejected_draft_is_hidden_and_source_text_remains(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "retrieval_only", "reason": "citation_check_failed",
                           "review_draft": "UNVERIFIED MODEL TEXT", "evidence": [self.source()]})
        self.assertNotIn("UNVERIFIED MODEL TEXT", output.getvalue())
        self.assertIn("1. Đúng mục đích sử dụng đất.", output.getvalue())
        self.assertIn("trang 8", output.getvalue())

    def test_group_format_failure_is_distinguished_from_quote_failure(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "retrieval_only", "reason": "answer_format_failed",
                           "review_draft": "BẢN CHƯA ĐỦ NHÓM", "evidence": [self.source()]})
        self.assertIn("chưa trình bày đúng các nhóm", output.getvalue())
        self.assertNotIn("BẢN CHƯA ĐỦ NHÓM", output.getvalue())
        self.assertIn(self.source()["text"], output.getvalue())

    def test_valid_draft_displays_answer_and_only_used_sources(self):
        other = {**self.source(), "citation_id": "S2", "title": "Unused source"}
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "needs_human_review", "review_draft": "Đúng mục đích [S1].",
                           "citation_check": {"used_citations": ["S1"]},
                           "evidence": [self.source(), other]})
        self.assertIn("Đúng mục đích [S1].", output.getvalue())
        self.assertIn("Điều 5, khoản 1", output.getvalue())
        self.assertNotIn("Unused source", output.getvalue())

    def test_loop_passes_question_literally_and_exit_sends_no_question(self):
        question = "--help; $(echo secret)"
        response = SimpleNamespace(returncode=0, stdout=json.dumps({"status": "needs_clarification"}))
        with patch("sys.argv", ["chat"]), patch("builtins.input", side_effect=["", question, "thoát"]):
            with patch("scripts.chat_legal.subprocess.run", return_value=response) as run:
                with contextlib.redirect_stdout(io.StringIO()):
                    main()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0][-2:], ["--", question])
        self.assertIn("--progress", run.call_args.args[0])
        self.assertNotIn("capture_output", run.call_args.kwargs)
        self.assertNotIn("shell", run.call_args.kwargs)

    def test_broad_draft_discloses_limited_source_coverage(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "needs_human_review", "review_draft": "Nội dung theo nguồn [S1].",
                           "answer_scope": "retrieved_sources_only", "coverage_verified": False,
                           "citation_check": {"used_citations": ["S1"]}, "evidence": [self.source()]})
        self.assertIn("Nội dung theo nguồn [S1].", output.getvalue())
        self.assertIn("chưa xác nhận bao phủ toàn bộ câu hỏi", output.getvalue())

    def test_question_cli_enables_broad_policy_for_terminal_child(self):
        from scripts.answer_legal_question import main as answer_main

        question = "Theo Luật Đất đai 2024, điều kiện chuyển nhượng quyền sử dụng đất là gì?"
        with patch("sys.argv", ["answer", question, "--generate"]), \
                patch("scripts.answer_legal_question.LegalRetriever") as retriever, \
                patch("scripts.answer_legal_question.load_pages", return_value={}), \
                patch("scripts.answer_legal_question.answer_from_retrieval") as answer, \
                patch("scripts.answer_legal_question.write_audit"), \
                contextlib.redirect_stdout(io.StringIO()):
            retriever.return_value.search_for_answer.return_value = {"elapsed_seconds": {}}
            answer.return_value = {"elapsed_seconds": {}}
            answer_main()
        self.assertTrue(answer.call_args.kwargs["allow_broad_questions"])
        self.assertTrue(answer.call_args.kwargs["compact_context"])
        self.assertTrue(answer.call_args.kwargs["detailed"])
        self.assertEqual(answer.call_args.kwargs["answer_cache_dir"], ".cache/legal_answers")
        self.assertTrue(answer.call_args.kwargs["live"])
        self.assertEqual(answer.call_args.args[0], question)
        retriever.return_value.search.assert_not_called()
        retriever.return_value.search_for_answer.assert_called_once_with(
            question, configuration="B", as_of_date=None)

    def test_intro_only_draft_shows_limit_before_text_and_all_source_bodies(self):
        other = {**self.source(), "citation_id": "S2", "title": "Khoản để đối chiếu",
                 "text": "Điều kiện đầy đủ còn có xác nhận không tranh chấp."}
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "needs_human_review", "review_draft": "BẢN DIỄN GIẢI [S1].",
                           "answer_scope": "retrieved_sources_only", "coverage_warning": "article_intro_only",
                           "citation_check": {"used_citations": ["S1"]},
                           "evidence": [self.source(), other]})
        rendered = output.getvalue()
        self.assertLess(rendered.index("chưa đủ để kết luận"), rendered.index("BẢN DIỄN GIẢI"))
        self.assertIn(other["text"], rendered)
        self.assertIn(self.source()["text"], rendered)

    def test_standard_answer_disables_prompt_and_answer_cache_optimizations(self):
        from scripts.answer_legal_question import main as answer_main

        with patch("sys.argv", ["answer", "Khoản 1 Điều 5 Luật Đất đai quy định gì?", "--standard-answer"]), \
                patch("scripts.answer_legal_question.LegalRetriever") as retriever, \
                patch("scripts.answer_legal_question.load_pages", return_value={}), \
                patch("scripts.answer_legal_question.answer_from_retrieval") as answer, \
                patch("scripts.answer_legal_question.write_audit"), \
                contextlib.redirect_stdout(io.StringIO()):
            retriever.return_value.search_for_answer.return_value = {"elapsed_seconds": {}}
            answer.return_value = {"elapsed_seconds": {}}
            answer_main()
        self.assertFalse(answer.call_args.kwargs["compact_context"])
        self.assertFalse(answer.call_args.kwargs["detailed"])
        self.assertIsNone(answer.call_args.kwargs["answer_cache_dir"])
        self.assertTrue(answer.call_args.kwargs["allow_broad_questions"])

    def test_standard_retrieval_is_an_explicit_legacy_diagnostic(self):
        from scripts.answer_legal_question import main as answer_main

        with patch("sys.argv", ["answer", "Câu hỏi", "--standard-retrieval"]), \
                patch("scripts.answer_legal_question.LegalRetriever") as retriever, \
                patch("scripts.answer_legal_question.load_pages", return_value={}), \
                patch("scripts.answer_legal_question.answer_from_retrieval") as answer, \
                patch("scripts.answer_legal_question.write_audit"), \
                contextlib.redirect_stdout(io.StringIO()):
            retriever.return_value.search.return_value = {"elapsed_seconds": {}}
            answer.return_value = {"elapsed_seconds": {}}
            answer_main()
        retriever.return_value.search_for_answer.assert_not_called()
        self.assertEqual(retriever.return_value.search.call_args.kwargs["top_k"], 5)
        self.assertFalse(retriever.return_value.search.call_args.kwargs["prefer_exact"])

    def test_partial_detailed_answer_is_visible_without_claiming_complete_coverage(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "partial_review", "detailed": True,
                           "review_draft": "UNVALIDATED FULL ANSWER",
                           "review_parts": [{"text": "Phần đã kiểm tra [S1]."}],
                           "coverage": {"selected_result_count": 7, "processed_chunk_ids": list(range(6)),
                                        "source_processing_complete": False, "answer_complete": False}})
        self.assertIn("Phần đã kiểm tra [S1].", output.getvalue())
        self.assertIn("6/7", output.getvalue())
        self.assertIn("chưa bao phủ đầy đủ", output.getvalue())
        self.assertNotIn("UNVALIDATED FULL ANSWER", output.getvalue())

    def test_incomplete_generation_explains_failed_processing_without_blame_on_source(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "retrieval_only", "detailed": True,
                           "reason": "detailed_answer_incomplete",
                           "batches": [{"error": "response_incomplete", "output_tokens": 1024}],
                           "coverage": {"selected_result_count": 9, "processed_chunk_ids": [],
                                        "source_processing_complete": False}})
        self.assertIn("bị dừng trước khi hoàn tất", output.getvalue())
        self.assertIn("0/9", output.getvalue())

    def test_progress_uses_stderr_while_stdout_remains_json(self):
        from scripts.answer_legal_question import main as answer_main

        stdout, stderr = io.StringIO(), io.StringIO()

        def respond(*args, **kwargs):
            kwargs["before_generate"]({"question_id": "q", "request_id": "batch_1"})
            return {"status": "needs_human_review", "elapsed_seconds": {}}

        with patch("sys.argv", ["answer", "Câu hỏi", "--progress", "--generate"]), \
                patch("scripts.answer_legal_question.LegalRetriever") as retriever, \
                patch("scripts.answer_legal_question.load_pages", return_value={}), \
                patch("scripts.answer_legal_question.answer_from_retrieval", side_effect=respond), \
                patch("scripts.answer_legal_question.write_audit"), \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            retriever.return_value.search_for_answer.return_value = {
                "status": "ok", "results": [1, 2, 3, 4, 5, 6], "elapsed_seconds": {}}
            answer_main()
        self.assertEqual(json.loads(stdout.getvalue())["status"], "needs_human_review")
        self.assertIn("6 đoạn nguồn", stderr.getvalue())
        self.assertIn("lượt xử lý 1", stderr.getvalue())

    def test_batch_timeout_is_visible_even_with_generic_incomplete_reason(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "retrieval_only", "detailed": True,
                           "reason": "detailed_answer_incomplete",
                           "batches": [{"error": "endpoint_timeout"}],
                           "coverage": {"selected_result_count": 9, "processed_chunk_ids": []}})
        self.assertIn("quá thời gian chờ", output.getvalue())
        self.assertIn("0/9", output.getvalue())

    def test_processed_sources_do_not_hide_missing_requested_clauses(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "partial_review", "detailed": True,
                           "review_parts": [{"text": "Mới giải thích ba khoản."}],
                           "coverage": {"selected_result_count": 9, "processed_chunk_ids": list(range(9)),
                                        "required_ids": [f"S{i}" for i in range(2, 10)],
                                        "missing_requested_chunk_ids": [f"c{i}" for i in range(4, 9)],
                                        "source_processing_complete": True, "answer_complete": False}})
        self.assertIn("9/9 đoạn", output.getvalue())
        self.assertIn("3/8", output.getvalue())
        self.assertIn("còn thiếu phần nguồn", output.getvalue())
        self.assertNotIn("Đủ mã nguồn bắt buộc", output.getvalue())

    def test_assigned_clause_sources_do_not_imply_semantic_verification(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "needs_human_review", "detailed": True,
                           "review_draft": "Khoản 1: Bản diễn giải cần đối chiếu [S1].",
                           "citation_origin": "assigned_from_requested_section",
                           "coverage": {"selected_result_count": 1, "processed_chunk_ids": ["c1"],
                                        "required_ids": ["S1"], "missing_requested_chunk_ids": [],
                                        "source_processing_complete": True, "answer_complete": True}})
        self.assertIn("đã gắn nguồn theo khoản: 1/1", output.getvalue())
        self.assertIn("nội dung diễn giải vẫn cần đối chiếu", output.getvalue())
        self.assertNotIn("Đủ mã nguồn bắt buộc", output.getvalue())

    def test_parent_source_uses_section_count_instead_of_unique_citation_count(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "retrieval_only", "detailed": True,
                           "citation_origin": "assigned_from_requested_section",
                           "coverage": {"required_ids": ["S1"], "required_section_count": 8,
                                        "missing_requested_chunk_ids": ["article_parent"],
                                        "missing_requested_section_count": 8}})
        self.assertIn("đã gắn nguồn theo khoản: 0/8", output.getvalue())

    def test_child_failure_allows_next_question_and_eof(self):
        responses = [SimpleNamespace(returncode=1, stdout="private error"),
                     SimpleNamespace(returncode=0, stdout=json.dumps({"status": "temporal_verification_required"}))]
        output = io.StringIO()
        with patch("sys.argv", ["chat"]), patch("builtins.input", side_effect=["question1", "question2", EOFError]):
            with patch("scripts.chat_legal.subprocess.run", side_effect=responses) as run:
                with contextlib.redirect_stdout(output):
                    main()
        self.assertEqual(run.call_count, 2)
        self.assertNotIn("private error", output.getvalue())
        self.assertIn("Cần xác minh hiệu lực", output.getvalue())
        self.assertIn("Đã kết thúc phiên", output.getvalue())

    def test_decomposed_vietnamese_exit_does_not_call_model(self):
        with patch("sys.argv", ["chat"]), patch("builtins.input", return_value=unicodedata.normalize("NFD", "THOÁT")):
            with patch("scripts.chat_legal.subprocess.run") as run:
                with contextlib.redirect_stdout(io.StringIO()):
                    main()
        run.assert_not_called()

    def test_stage_timings_distinguish_retrieval_and_generation_wait(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            render_answer({"status": "temporal_verification_required",
                           "elapsed_seconds": {"retrieval": 0.8, "generation_request_total": 120.1,
                                               "total": 121.2}})
        self.assertIn("Tra cứu: 0.8 giây", output.getvalue())
        self.assertIn("Soạn trả lời: 120.1 giây", output.getvalue())
        self.assertIn("Tổng: 121.2 giây", output.getvalue())


if __name__ == "__main__":
    unittest.main()
