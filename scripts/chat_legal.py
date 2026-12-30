#!/usr/bin/env python3
"""Interactive terminal questions using the existing audited one-question CLI."""

import argparse
import json
import os
import subprocess
import sys
import unicodedata


EXIT_WORDS = {"thoát", "thoat", "exit", "quit", "/exit"}
REASONS = {
    "citation_check_failed": "Bản nháp chưa đạt kiểm tra trích dẫn; xem nguyên văn nguồn bên dưới.",
    "answer_format_failed": "Bản nháp chưa trình bày đúng các nhóm được yêu cầu; xem nguyên văn nguồn bên dưới.",
    "context_token_budget_exceeded": "Các đoạn nguồn vượt ngân sách ngữ cảnh; hãy hỏi phạm vi hẹp hơn.",
    "multi_article_coverage_unverified": "Chưa xác nhận đủ căn cứ cho nhiều Điều; hãy hỏi riêng từng Điều/Khoản.",
    "evidence_coverage_unverified": "Hãy nêu rõ tên hoặc số văn bản và Điều/Khoản cần hỏi.",
    "question_scope_ambiguous": "Cần xác định lại văn bản hoặc phạm vi câu hỏi.",
    "endpoint_timeout": "Mô hình trả lời quá hạn; xem các đoạn nguồn đã tìm được.",
    "endpoint_unavailable": "Chưa kết nối được mô hình; xem các đoạn nguồn đã tìm được.",
    "detailed_answer_incomplete": "Chưa tổng hợp được câu trả lời đầy đủ từ mọi phần nguồn đã chọn.",
}


def render_answer(result):
    if result.get("status") == "literal":
        print(result["answer"], flush=True)
        return
    if result.get("safe_reply"):
        print(result["safe_reply"])
    if result.get("scope_notice"):
        print("\nPhạm vi giả định: " + result["scope_notice"])
    status = result.get("status")
    draft = result.get("review_draft") if status == "needs_human_review" else None
    intro_only = result.get("coverage_warning") == "article_intro_only"
    parts = result.get("review_parts", []) if status == "partial_review" else []
    if draft:
        print("\nTrả lời — bản nháp cần đối chiếu nguồn:")
        if intro_only:
            print("Nguồn được dẫn chỉ là đoạn mở đầu Điều, chưa đủ để kết luận điều kiện được hưởng quyền. "
                  "Hãy đối chiếu các khoản và nguyên văn nguồn bên dưới.")
        print(draft)
        for index, question in enumerate(result.get("case_analysis", {}).get("follow_up_questions", []), 1):
            if index == 1:
                print("\nThông tin cần làm rõ")
            print(f"{index}. {question}")
        if result.get("answer_scope") == "retrieved_sources_only":
            print("\nPhạm vi: trả lời theo các nguồn đã tìm được; chưa xác nhận bao phủ toàn bộ câu hỏi.")
        elif result.get("answer_scope") == "conditional_sources_only":
            print("\nĐây là trả lời theo giả định được nêu; chưa khẳng định văn bản nào là ý định của bạn.")
    elif parts:
        print("\nCác phần giải thích đã kiểm tra — chưa có câu trả lời tổng hợp đầy đủ:")
        for index, part in enumerate(parts, 1):
            print(f"\nPhần {index}:\n{part['text']}")
    else:
        title = {
            "temporal_verification_required": "Cần xác minh hiệu lực pháp lý tại thời điểm được hỏi.",
            "needs_clarification": "Cần làm rõ câu hỏi.",
            "insufficient_evidence": "Chưa đủ căn cứ để trả lời.",
        }.get(status, "Kết quả tra cứu — chưa có bản nháp hợp lệ.")
        print("\n" + title)
        reason = result.get("reason")
        if reason:
            message = REASONS.get(reason)
            if message:
                print(message)
            elif "_" not in reason:
                print(reason)
            else:
                print("Chưa thể tạo bản nháp hợp lệ từ các nguồn đã tìm được.")
    if result.get("detailed"):
        coverage = result.get("coverage", {})
        if any(batch.get("error") == "response_incomplete" for batch in result.get("batches", [])):
            print("Một lượt trả lời bị dừng trước khi hoàn tất; phần đó chưa được tính là xử lý thành công.")
        if any(batch.get("error") == "endpoint_timeout" for batch in result.get("batches", [])):
            print("Một lượt soạn trả lời quá thời gian chờ; chưa có bản trả lời hoàn chỉnh từ lượt đó.")
        selected = coverage.get("selected_result_count", len(result.get("evidence", [])))
        processed = len(coverage.get("processed_chunk_ids", []))
        print(f"\nNguồn đã xử lý: {processed}/{selected} đoạn được chọn.")
        if coverage.get("required_ids"):
            required = coverage.get("required_section_count", len(coverage["required_ids"]))
            missing = coverage.get("missing_requested_section_count", len(coverage.get("missing_requested_chunk_ids", [])))
            assigned = result.get("citation_origin") == "assigned_from_requested_section"
            if assigned:
                label = "Phần trả lời theo giả định đã gắn nguồn" if result.get("answer_scope") == "conditional_sources_only" else "Phần trả lời đã gắn nguồn theo khoản"
                print(f"{label}: {required - missing}/{required}.")
            else:
                print(f"Phần nguồn bắt buộc có trích dẫn trong bản trả lời: {required - missing}/{required}.")
            if missing:
                print("Bản trả lời còn thiếu phần nguồn đã yêu cầu; chưa được coi là đầy đủ.")
            elif assigned:
                print("Nguồn được gắn theo thứ tự khoản; nội dung diễn giải vẫn cần đối chiếu với từng khoản.")
            else:
                print("Đủ mã nguồn bắt buộc; nội dung diễn giải vẫn cần đối chiếu từng khoản.")
        if not coverage.get("source_processing_complete", False):
            print("Một phần nguồn chưa được xử lý thành công; kết quả chưa bao phủ đầy đủ các nguồn đã chọn.")
        elif not coverage.get("answer_complete", False):
            print("Đã xử lý nguồn nhưng chưa có bản tổng hợp hoàn chỉnh cho toàn bộ câu hỏi.")
    used = set(result.get("citation_check", {}).get("used_citations", []))
    evidence = [row for row in result.get("evidence", [])
                if not draft or intro_only or row["citation_id"] in used]
    if evidence:
        print("\nNguồn:" if draft else "\nCác đoạn nguồn tham khảo:")
        for source in evidence:
            label = f"[{source['citation_id']}] {source.get('title') or source['document_number']}"
            if source.get("document_number") and source["document_number"] not in label:
                label += " — " + source["document_number"]
            if source.get("article"):
                label += f" — Điều {source['article']}"
            if source.get("clause"):
                label += f", khoản {source['clause']}"
            print(label)
            for span in source.get("source_spans", []):
                print(f"  {span['source_file']} — trang {span['page']}")
            if not draft or intro_only:
                print(source["text"].rstrip() + "\n")
    seconds = result.get("elapsed_seconds", {}).get("total")
    if isinstance(seconds, (int, float)):
        elapsed = result["elapsed_seconds"]
        retrieval = elapsed.get("retrieval")
        generation = elapsed.get("generation_request_total", elapsed.get("generation", 0))
        if isinstance(retrieval, (int, float)) and isinstance(generation, (int, float)):
            print(f"\nTra cứu: {retrieval:.1f} giây · Soạn trả lời: {generation:.1f} giây · Tổng: {seconds:.1f} giây.")
        else:
            print(f"\nThời gian: {seconds:.1f} giây.")
    print(flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-log", default="data/reports/local_rag_queries.jsonl")
    args = parser.parse_args()
    runner = None
    if os.getenv("DIALUAT_ARM", "A").upper() != "A":
        from src.services.kimi_runner import KimiRunner, selected_arm
        from src.generation.gemini_client import generation_client
        runner = KimiRunner(selected_arm(), agentic=os.getenv("DIALUAT_AGENTIC", "1") == "1",
                            client=generation_client())
    print((f"HỎI ĐÁP PHÁP LUẬT · {runner.client.model} (chỉ câu đã duyệt)\n" if runner else "HỎI ĐÁP PHÁP LUẬT CỤC BỘ\n") +
          "Mỗi câu hỏi được xử lý độc lập. Nêu rõ văn bản, Điều/Khoản nếu có.\n"
          "Ví dụ: Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?\n"
          "Nhập 'thoát' hoặc nhấn Ctrl+D để kết thúc.\n", flush=True)
    try:
        while True:
            question = unicodedata.normalize("NFC", input("Bạn: ").strip())
            if not question:
                continue
            if question.casefold() in EXIT_WORDS:
                break
            print("Đang tra cứu và soạn câu trả lời...", flush=True)
            if runner:
                render_answer(runner.answer(question, on_progress=print))
                continue
            # A separate process releases embedding memory after each question on the 4 GB Docker VM.
            response = subprocess.run(
                [sys.executable, "-m", "scripts.answer_legal_question", "--generate",
                 "--progress", "--audit-log", args.audit_log, "--", question],
                stdout=subprocess.PIPE, text=True, encoding="utf-8")
            if response.returncode:
                print("Chưa xử lý được câu hỏi. Kiểm tra câu hỏi, mốc ngày và Docker rồi thử lại.\n", flush=True)
                continue
            try:
                result = json.loads(response.stdout)
                if not isinstance(result, dict):
                    raise ValueError("Expected a result object")
            except (ValueError, TypeError):
                print("Chưa đọc được phản hồi. Hãy thử lại câu hỏi.\n", flush=True)
                continue
            render_answer(result)
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        if runner:
            runner.close()
    print("Đã kết thúc phiên hỏi đáp.", flush=True)


if __name__ == "__main__":
    main()
