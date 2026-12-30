#!/usr/bin/env python3
"""Prepare a source-audited legal answer; optionally call the pinned Qwen model."""

import argparse
import json
import os
import sys
import time
import uuid

from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import answer_from_retrieval, public_result, write_audit
from src.retrieval.legal_retriever import LegalRetriever


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--as-of-date")
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--audit-log", default="data/reports/local_rag_queries.jsonl")
    parser.add_argument("--question-id", default=None)
    parser.add_argument("--progress", action="store_true", help="Show processing progress on stderr")
    parser.add_argument("--standard-retrieval", action="store_true",
                        help="Use original dense B without exact lookup or query-vector cache")
    parser.add_argument("--standard-answer", action="store_true",
                        help="Use the original short answer pipeline without the validated answer cache")
    args = parser.parse_args()
    if os.getenv("DIALUAT_ARM", "A").upper() != "A":
        from src.services.kimi_runner import KimiRunner, selected_arm
        from src.generation.gemini_client import generation_client
        if args.standard_retrieval or args.standard_answer:
            parser.error("Chế độ standard chỉ áp dụng cho Qwen.")
        runner = KimiRunner(selected_arm(), agentic=os.getenv("DIALUAT_AGENTIC", "1") == "1",
                            client=generation_client())
        try:
            result = runner.answer(args.question, args.generate, args.as_of_date,
                                   (lambda text: print(text, file=sys.stderr)) if args.progress else None)
            write_audit(args.audit_log, {k: result[k] for k in
                         ("corpus_version", "arm", "model", "timing", "kimi_status")})
            print(json.dumps(result, ensure_ascii=False, indent=2))
        finally:
            runner.close()
        return
    started = time.monotonic()
    retriever = LegalRetriever(query_cache_dir=None if args.standard_retrieval else ".cache/legal_query_vectors")
    initialized = time.monotonic()
    if args.standard_retrieval:
        retrieval = retriever.search(args.question, configuration="B", top_k=5,
                                     as_of_date=args.as_of_date, prefer_exact=False)
    else:
        retrieval = retriever.search_for_answer(args.question, configuration="B", as_of_date=args.as_of_date)
    retrieval["elapsed_seconds"]["retrieval_initialization"] = initialized - started
    retrieval["elapsed_seconds"]["retrieval"] = time.monotonic() - started
    if args.progress and retrieval["status"] == "ok":
        print(f"Đã tìm {len(retrieval['results'])} đoạn nguồn. Đang kiểm tra nguồn...", file=sys.stderr, flush=True)
    # Release encoder weights before Qwen runs in the shared 4 GB Docker VM.
    del retriever
    pages = load_pages()
    requests = 0

    def before_generate(row):
        nonlocal requests
        write_audit(args.audit_log, {"event": "request_attempt", **row})
        requests += 1
        if args.progress:
            if row.get("stage") == "source_batch":
                message = f"Đang đọc nguồn và soạn phần {row['batch_index']}/{row['batch_count']}..."
            elif row.get("stage") == "final_synthesis":
                message = "Đang tổng hợp các phần thành câu trả lời..."
            else:
                message = f"Đang soạn câu trả lời, lượt xử lý {requests}..."
            print(message, file=sys.stderr, flush=True)

    result = answer_from_retrieval(args.question, retrieval, pages, live=args.generate,
                                   detailed=not args.standard_answer,
                                   allow_broad_questions=True,
                                   compact_context=not args.standard_answer,
                                   answer_cache_dir=None if args.standard_answer else ".cache/legal_answers",
                                   question_id=args.question_id or "local_" + uuid.uuid4().hex[:12],
                                   before_generate=before_generate)
    result["retrieval_route"] = retrieval.get("retrieval_route", "dense")
    result["query_embedding_cache"] = retrieval.get("query_embedding_cache", "not_used")
    result["retrieval_coverage"] = retrieval.get("coverage", {})
    result["elapsed_seconds"]["total"] = time.monotonic() - started
    write_audit(args.audit_log, result)
    print(json.dumps(public_result(result), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
