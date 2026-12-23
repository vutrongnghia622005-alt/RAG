#!/usr/bin/env python3
"""Evaluate frozen legal retrieval; drafts produce diagnostics, never final TEST claims."""

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path

import numpy as np

from src.retrieval.legal_retriever import LegalRetriever


def percentile(values, quantile):
    return round(float(np.percentile(values, quantile)), 4) if values else None


def score_question(question, found):
    if question["answerability"] != "answerable":
        return None
    ids = [item["chunk_id"] for item in found]
    gold = set(question["gold_chunk_ids"])
    groups = [set(group) for group in question["gold_evidence_groups"]]
    matched = len(set(ids[:20]) & gold)
    first = next((index + 1 for index, cid in enumerate(ids[:10]) if cid in gold), None)
    covered = sum(bool(group & set(ids[:5])) for group in groups)
    return {"hit_at_5": int(bool(set(ids[:5]) & gold)), "recall_at_20": matched / len(gold),
            "mrr_at_10": 1 / first if first else 0,
            "evidence_coverage_at_5": covered / len(groups),
            "all_evidence_hit_at_5": int(covered == len(groups)) if len(groups) > 1 else None}


def source_is_valid(row, files, pages):
    metadata = row["metadata"]
    parts = []
    for span in metadata.get("source_spans") or []:
        file_row = files.get(span.get("file_id"))
        page = pages.get((span.get("file_id"), span.get("page_number")))
        start, end = span.get("clean_char_start"), span.get("clean_char_end")
        if (not file_row or not Path(file_row["raw_relative_path"]).is_file() or not page
                or not isinstance(start, int) or not isinstance(end, int)
                or not 0 <= start < end <= len(page["text"])):
            return False
        parts.append(span.get("joiner_before", "") + page["text"][start:end])
    return bool(parts) and "".join(parts) == metadata.get("text")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, default=Path("evaluation/gold_questions_draft.jsonl"))
    parser.add_argument("--index-dir", default="data/processed/embeddinggemma2/legal_f64d025715f6b133")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--configurations", default="ABC")
    parser.add_argument("--max-questions", type=int)
    parser.add_argument("--diagnostic-draft", action="store_true")
    parser.add_argument("--frozen-config", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if not args.configurations or set(args.configurations) - set("ABCDE"):
        parser.error("configurations must contain only A/B/C/D/E")
    if args.max_questions is not None and args.max_questions < 1:
        parser.error("max-questions must be positive")
    gold = [json.loads(line) for line in args.gold.read_text().splitlines()]
    gold_hash = hashlib.sha256(args.gold.read_bytes()).hexdigest()
    selected = [row for row in gold if row["split"] == args.split]
    if args.max_questions:
        selected = selected[:args.max_questions]
    if not selected:
        parser.error("No questions selected")
    unreviewed = [row["question_id"] for row in selected if row.get("review_status") != "approved"]
    if unreviewed and (args.split == "test" or not args.diagnostic_draft):
        parser.error(f"{len(unreviewed)} labels need human source review; TEST is locked")
    if args.split == "test":
        if args.diagnostic_draft or args.max_questions:
            parser.error("TEST must use the full reviewed split without diagnostic mode")
        dev_ids = {row["question_id"] for row in gold if row["split"] == "dev"}
        test_ids = {row["question_id"] for row in gold if row["split"] == "test"}
        if (len(gold) != 100 or len(dev_ids) != 60 or len(test_ids) != 40
                or not dev_ids.isdisjoint(test_ids)
                or any(row.get("review_status") != "approved"
                       or row.get("review_source") != "owner_gold_review_sheet"
                       or not row.get("reviewer_name") or not row.get("reviewed_on")
                       or row.get("corpus_version") != gold[0]["corpus_version"] for row in gold)):
            parser.error("TEST requires 100 source-reviewed gold labels: 60 DEV and 40 TEST")
        if not args.frozen_config or not args.frozen_config.is_file():
            parser.error("TEST requires --frozen-config chosen after approved DEV")
        frozen = json.loads(args.frozen_config.read_text())
        if (frozen.get("status") != "frozen_after_approved_dev"
                or frozen.get("gold_sha256") != gold_hash
                or frozen.get("corpus_version") != gold[0]["corpus_version"]
                or args.configurations != frozen.get("configuration")):
            parser.error("Frozen TEST config does not match approved gold, corpus or requested configuration")
        dev_path = Path(frozen.get("dev_report_path", ""))
        if not dev_path.is_file() or hashlib.sha256(dev_path.read_bytes()).hexdigest() != frozen.get("dev_report_sha256"):
            parser.error("Frozen DEV report is missing or changed")
        dev = json.loads(dev_path.read_text())
        if (dev.get("status") != "REVIEWED_EVALUATION" or dev.get("split") != "dev"
                or dev.get("gold_sha256") != gold_hash
                or dev.get("corpus_version") != gold[0]["corpus_version"]
                or len(dev.get("selected_question_ids", [])) != 60
                or set(dev["selected_question_ids"]) != dev_ids
                or set(dev.get("configurations", {})) != set("ABCD")
                or any(summary.get("questions") != 60 for summary in dev["configurations"].values())):
            parser.error("Frozen DEV report must compare A/B/C/D on all 60 reviewed DEV questions")
    retriever = LegalRetriever(args.index_dir)
    version = retriever.hybrid.manifest["corpus_version"]
    if any(row["corpus_version"] != version for row in selected):
        parser.error("Gold corpus_version differs from index")
    files = {row["file_id"]: row for row in
             (json.loads(line) for line in Path("data/manifests/files.jsonl").read_text().splitlines())}
    pages = {(row["file_id"], row["page_number"]): row for row in
             (json.loads(line) for line in Path("data/interim/pages_clean.jsonl").read_text().splitlines())}
    if args.output_dir.exists():
        parser.error("Output directory exists; use a new evaluation version")
    args.output_dir.mkdir(parents=True)
    summaries = {}
    with (args.output_dir / "retrieval_results.jsonl").open("w") as stream:
        for configuration in args.configurations:
            metrics, latencies, statuses, errors = [], [], {}, []
            stage_times, source_results, valid_source_results = {}, 0, 0
            for question in selected:
                started = time.monotonic()
                result = retriever.search(question["question"], configuration=configuration,
                                          top_k=20, as_of_date=question.get("as_of_date"))
                elapsed = time.monotonic() - started
                for stage, seconds in result["elapsed_seconds"].items():
                    stage_times.setdefault(stage, []).append(seconds)
                statuses[result["status"]] = statuses.get(result["status"], 0) + 1
                found = result["results"]
                source_checks = [source_is_valid(row, files, pages) for row in found]
                source_results += len(source_checks)
                valid_source_results += sum(source_checks)
                source_valid = all(source_checks) if found else None
                if source_valid is False:
                    errors.append({"question_id": question["question_id"], "reason": "invalid_source"})
                scored = score_question(question, found)
                if scored is not None:
                    metrics.append(scored)
                    if not scored["hit_at_5"]:
                        errors.append({"question_id": question["question_id"],
                                       "reason": "missing_gold_top5", "gold_chunk_ids": question["gold_chunk_ids"],
                                       "top5": [row["chunk_id"] for row in found[:5]]})
                latencies.append(elapsed)
                payload = {
                    "question_id": question["question_id"], "split": args.split,
                    "question": question["question"], "search_query": result["search_query"],
                    "answerability": question["answerability"],
                    "gold_review_status": question["review_status"], "configuration": configuration,
                    "status": result["status"], "reason": result["reason"],
                    "filters": result["filters"], "scope": result["scope"],
                    "corpus_version": version, "model_revision": result["model_revision"],
                    "rrf_k": result["rrf_k"], "elapsed_seconds": result["elapsed_seconds"],
                    "wall_seconds": round(elapsed, 4), "metrics": scored,
                    "dense": [{"chunk_id": item["chunk_id"], "score": item["score"]} for item in result["dense"]],
                    "bm25": [{"chunk_id": item["chunk_id"], "score": item["score"]} for item in result["bm25"]],
                    "results": [{"chunk_id": item["chunk_id"], "score": item["score"],
                                 "dense_rank": item.get("dense_rank"), "bm25_rank": item.get("bm25_rank"),
                                 "pre_rerank_rank": item.get("pre_rerank_rank"),
                                 "rerank_rank": item.get("rerank_rank"),
                                 "rerank_score": item.get("rerank_score"),
                                 "document_id": item["metadata"]["document_id"],
                                 "document_number": item["metadata"].get("document_number"),
                                 "display_title": item["metadata"].get("display_title"),
                                 "article_number": item["metadata"].get("article_number"),
                                 "clause": item["metadata"].get("clause"),
                                 "text": item["metadata"]["text"][item["metadata"]["embedding_char_start"]:
                                                                  item["metadata"]["embedding_char_end"]],
                                 "source_spans": item["metadata"].get("source_spans")}
                                for item in found],
                    "source_valid": source_valid,
                    "rerank": result.get("rerank"),
                }
                stream.write(json.dumps(payload, ensure_ascii=False) + "\n")
                print(f"{configuration} {question['question_id']} {result['status']} {elapsed:.2f}s", flush=True)
            answerable = len(metrics)
            summaries[configuration] = {
                "questions": len(selected), "answerable": answerable, "statuses": statuses,
                "hit_at_5": sum(row["hit_at_5"] for row in metrics) / answerable if answerable else None,
                "recall_at_20": statistics.mean(row["recall_at_20"] for row in metrics) if answerable else None,
                "mrr_at_10": statistics.mean(row["mrr_at_10"] for row in metrics) if answerable else None,
                "evidence_coverage_at_5": statistics.mean(row["evidence_coverage_at_5"] for row in metrics) if answerable else None,
                "all_evidence_hit_at_5": statistics.mean(row["all_evidence_hit_at_5"] for row in metrics
                                                           if row["all_evidence_hit_at_5"] is not None)
                                           if any(row["all_evidence_hit_at_5"] is not None for row in metrics) else None,
                "latency_median_seconds": round(statistics.median(latencies), 4),
                "latency_p95_seconds": percentile(latencies, 95),
                "stage_latency_seconds": {stage: {"median": round(statistics.median(values), 4),
                                                   "p95": percentile(values, 95), "measured_questions": len(values)}
                                          for stage, values in stage_times.items()},
                "source_validity": {"valid_results": valid_source_results,
                                    "total_results": source_results,
                                    "rate": valid_source_results / source_results if source_results else None},
                "errors": errors,
            }
    report = {"status": "DRAFT_DIAGNOSTIC_NOT_ACCEPTANCE" if unreviewed else "REVIEWED_EVALUATION",
              "gold": str(args.gold), "gold_sha256": gold_hash,
              "corpus_version": version, "split": args.split,
              "selected_question_ids": [row["question_id"] for row in selected],
              "unreviewed_labels": len(unreviewed), "configurations": summaries,
              "reranker_license": "CC BY-NC 4.0" if "D" in args.configurations else None}
    (args.output_dir / "retrieval_evaluation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"output_dir": str(args.output_dir), "status": report["status"],
                      "questions": len(selected), "configurations": list(summaries)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
