#!/usr/bin/env python3
"""Replay frozen B retrieval on approved DEV; optionally smoke up to three Qwen requests."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import answer_from_retrieval, public_result, write_audit


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def latency_summary(values):
    ordered = sorted(values)
    def percentile(fraction):
        index = (len(ordered) - 1) * fraction
        lower = int(index)
        upper = min(lower + 1, len(ordered) - 1)
        return round(ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower), 4)
    return {"count": len(ordered), "p50": percentile(0.5), "p95": percentile(0.95)} if ordered else {
        "count": 0, "p50": None, "p95": None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--live", action="store_true", help="Send at most three DEV requests to Qwen")
    parser.add_argument("--max-model-requests", type=int, default=3)
    parser.add_argument("--question-ids", nargs="+", help="Run selected approved DEV IDs in this order")
    args = parser.parse_args()
    if args.output_dir.exists():
        parser.error("Output directory exists; choose a new run")
    if not 0 <= args.max_model_requests <= 3:
        parser.error("Smoke run permits 0..3 model requests")
    frozen = json.loads(Path("evaluation/config_frozen.json").read_text())
    generation_frozen = json.loads(Path("evaluation/generation_input_freeze.json").read_text())
    report_path = Path(frozen["dev_report_path"])
    retrieval_path = Path("data/reports/evaluation_dev_reviewed_v1/retrieval_results.jsonl")
    metadata_path = Path("data/processed/embeddinggemma2/legal_f64d025715f6b133/metadata.jsonl")
    report = json.loads(report_path.read_text())
    corpus = json.loads(Path("data/manifests/corpus_manifest.json").read_text())
    index = json.loads(Path("data/processed/embeddinggemma2/legal_f64d025715f6b133/manifest.json").read_text())
    if (frozen["status"] != "frozen_after_approved_dev" or frozen["configuration"] != "B"
            or generation_frozen["retrieval_configuration"] != "B"
            or digest("evaluation/gold_questions_reviewed.jsonl") != frozen["gold_sha256"]
            or digest(report_path) != frozen["dev_report_sha256"]
            or digest(retrieval_path) != generation_frozen["retrieval_results_sha256"]
            or digest(metadata_path) != generation_frozen["index_metadata_sha256"]
            or report["status"] != "REVIEWED_EVALUATION" or report["split"] != "dev"
            or report["gold_sha256"] != frozen["gold_sha256"]
            or report["corpus_version"] != frozen["corpus_version"]
            or set(report["selected_question_ids"]) != {row["question_id"] for row in rows(
                "evaluation/gold_questions_reviewed.jsonl") if row["split"] == "dev"}
            or report["configurations"]["B"]["questions"] != 60
            or generation_frozen["corpus_version"] != frozen["corpus_version"]
            or corpus["corpus_version"] != frozen["corpus_version"]
            or index["corpus_sha256"] != corpus["corpus_sha256"]
            or index["metadata_sha256"] != digest(metadata_path)
            or digest("data/processed/documents.jsonl") != corpus["documents_sha256"]
            or digest("data/manifests/files.jsonl") != corpus["files_manifest_sha256"]
            or digest("data/interim/pages_clean.jsonl") != corpus["pages_clean_sha256"]):
        parser.error("Frozen gold, DEV retrieval report or index changed")
    gold = {row["question_id"]: row for row in rows("evaluation/gold_questions_reviewed.jsonl")
            if row["split"] == "dev" and row["review_status"] == "approved"}
    retrieval = [row for row in rows(retrieval_path)
                 if row["configuration"] == "B" and row["question_id"] in gold]
    if len(gold) != 60 or len(retrieval) != 60 or {row["question_id"] for row in retrieval} != set(gold):
        parser.error("Frozen B DEV retrieval does not match 60 approved gold questions")
    if args.question_ids:
        if len(set(args.question_ids)) != len(args.question_ids) or set(args.question_ids) - set(gold):
            parser.error("--question-ids must be distinct approved DEV IDs")
        by_id = {row["question_id"]: row for row in retrieval}
        retrieval = [by_id[question_id] for question_id in args.question_ids]
    meta = {row["chunk_id"]: row for row in rows(metadata_path)}
    docs = {row["document_id"]: row for row in rows("data/processed/documents.jsonl")}
    files = {row["file_id"]: row for row in rows("data/manifests/files.jsonl")}
    pages = load_pages()
    args.output_dir.mkdir(parents=True)
    runtime_manifest = Path("models/local_qwen35_manifest.json")
    (args.output_dir / "run_manifest.json").write_text(json.dumps({
        "corpus_version": corpus["corpus_version"], "retrieval_configuration": "B",
        "gold_sha256": frozen["gold_sha256"],
        "retrieval_results_sha256": digest(retrieval_path),
        "generation_code_sha256": {path: digest(path) for path in (
            "src/generation/legal_answer.py", "src/generation/qwen38_client.py",
            "src/generation/legal_pipeline.py", "evaluation/evaluate_legal_answers.py")},
        "runtime": json.loads(runtime_manifest.read_text()) if runtime_manifest.exists() else None,
        "selected_question_ids": [row["question_id"] for row in retrieval],
        "gold_used_for_gate": False, "live": args.live}, ensure_ascii=False, indent=2) + "\n")
    counts, output, requests = Counter(), [], 0
    for result in retrieval:
        label = gold[result["question_id"]]
        if result["corpus_version"] != label["corpus_version"]:
            raise ValueError("DEV retrieval corpus differs from approved gold")
        selected = []
        for hit in result["results"][:5]:
            chunk = meta[hit["chunk_id"]]
            if hit["document_id"] != chunk["document_id"] or hit["source_spans"] != chunk["source_spans"]:
                raise ValueError(f"Frozen retrieval metadata mismatch: {hit['chunk_id']}")
            selected.append({"chunk_id": hit["chunk_id"], "metadata": {
                **docs[chunk["document_id"]], **chunk,
                "source_files": [files[span["file_id"]] for span in chunk["source_spans"]]}})
        row = answer_from_retrieval(
            label["question"], {**result, "results": selected, "elapsed_seconds": {}}, pages,
            live=args.live and requests < args.max_model_requests, question_id=result["question_id"],
            before_generate=lambda attempt: write_audit(args.output_dir / "request_attempts.jsonl", attempt))
        requests += row["generation_requests"]
        status = row["gate_status"]
        selected_ids = {item["chunk_id"] for item in row["evidence"]}
        missing_gold_groups = [sorted(set(group)) for group in label["gold_evidence_groups"]
                               if not selected_ids.intersection(group)]
        row.update({"gold_answerability": label["answerability"], "missing_gold_groups": missing_gold_groups})
        row["retrieval_execution"] = "frozen_B_replay"
        row["frozen_retrieval_elapsed_seconds"] = result["elapsed_seconds"]
        counts[status] += 1
        if "_diagnostics" in row:
            write_audit(args.output_dir / "generation_debug.jsonl",
                        {"question_id": row["question_id"], **row["_diagnostics"]})
        output.append(public_result(row))
        write_audit(args.output_dir / "answers.jsonl", public_result(row))
    summary = {"status": "DEV_PREFLIGHT_ONLY" if not args.live else "DEV_SMOKE_NEEDS_HUMAN_REVIEW",
               "questions": len(output), "gate_counts": dict(counts), "model_requests": requests,
               "answer_status_counts": dict(Counter(row["status"] for row in output)),
               "gold_used_for_gate": False, "retrieval_execution": "frozen_B_replay",
               "blocked_negative_questions": sum(row["gold_answerability"] != "answerable"
                                                  and row["generation_requests"] == 0 for row in output),
               "negative_questions": sum(row["gold_answerability"] != "answerable" for row in output),
               "allowed_questions_missing_gold_groups": sum(row["gate_status"] == "answerable"
                                                             and bool(row["missing_gold_groups"]) for row in output),
               "latency_seconds": {stage: latency_summary([row["elapsed_seconds"][stage]
                                                            for row in output if stage in row["elapsed_seconds"]])
                                   for stage in ("context", "generation", "citation_check", "answer_pipeline")},
               "usage": {key: sum(row.get("usage", {}).get(key, 0) for row in output)
                         for key in ("prompt_tokens", "completion_tokens", "total_tokens")},
               "semantic_quality": "not_verified", "test_generation": "not_run"}
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
