#!/usr/bin/env python3
"""Benchmark 50 source-linked legal questions using fresh B retrieval and local Qwen."""

import argparse
import csv
import hashlib
import json
import re
import time
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from evaluation.evaluate_legal_answers import latency_summary
from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import answer_from_retrieval, public_result, write_audit


INDEX = Path("data/processed/embeddinggemma2/legal_f64d025715f6b133")
CODE_FILES = ["evaluation/benchmark_legal_50.py", "src/generation/legal_answer.py",
              "src/generation/legal_pipeline.py", "src/generation/qwen38_client.py",
              "src/retrieval/legal_retriever.py", "src/retrieval/hybrid_retriever.py",
              "src/retrieval/legal_filters.py"]


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def normalize(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold()))


def load_dataset(path):
    questions = rows(path)
    if (len(questions) != 50 or len({q["question_id"] for q in questions}) != 50
            or len({normalize(q["question"]) for q in questions}) != 50):
        raise ValueError("Benchmark must have exactly 50 distinct IDs and questions")
    chunks = {q["chunk_id"]: q for q in rows("data/processed/chunks_legal.jsonl")}
    for q in questions:
        if q["expected_status"] not in {"answerable", "temporal_verification_required", "needs_clarification"}:
            raise ValueError(f"Unknown expected status: {q['question_id']}")
        if q["expected_status"] == "answerable" and (not q["gold_chunk_ids"] or not q["gold_evidence_groups"]):
            raise ValueError(f"Missing source answer: {q['question_id']}")
        if any(not normalize(phrase) for phrase in q.get("required_phrases", [])):
            raise ValueError(f"Empty required phrase: {q['question_id']}")
        for citation in q["gold_citations"]:
            cid = citation["chunk_id"]
            if cid not in chunks or citation["quote"] not in chunks[cid]["text"]:
                raise ValueError(f"Gold quote not in frozen chunk: {q['question_id']}")
            if citation["source_spans"] != chunks[cid]["source_spans"]:
                raise ValueError(f"Gold source span mismatch: {q['question_id']}")
        if set(q["gold_chunk_ids"]) - chunks.keys():
            raise ValueError(f"Unknown gold chunk: {q['question_id']}")
        if any(not group or not set(group).issubset(set(q["gold_chunk_ids"]))
               for group in q["gold_evidence_groups"]):
            raise ValueError(f"Invalid gold evidence groups: {q['question_id']}")
    return questions


def input_hashes(dataset):
    files = [str(dataset), "data/manifests/corpus_manifest.json", "data/processed/chunks_legal.jsonl",
             "data/interim/pages_clean.jsonl", "data/manifests/files.jsonl", "data/processed/documents.jsonl",
             str(INDEX / "manifest.json"), str(INDEX / "metadata.jsonl"), str(INDEX / "embeddings.npy"),
             "models/local_qwen35_manifest.json", *CODE_FILES]
    return {file: digest(file) for file in files}


def verify_manifest(directory, dataset):
    manifest = json.loads((directory / "run_manifest.json").read_text())
    if manifest["input_hashes"] != input_hashes(dataset):
        raise ValueError("Dataset, corpus, model manifest or benchmark code changed; start a new run")
    return manifest


def validate_prefix(completed, questions):
    expected = [q["question_id"] for q in questions[:len(completed)]]
    if [row["question_id"] for row in completed] != expected:
        raise ValueError("Checkpoint is not a distinct ordered prefix of benchmark questions")


def retrieve(questions, directory, dataset, resume):
    from src.retrieval.legal_retriever import LegalRetriever
    if directory.exists():
        if not resume:
            raise ValueError("Output exists; use a new directory or --resume")
        verify_manifest(directory, dataset)
    else:
        directory.mkdir(parents=True)
        (directory / "run_manifest.json").write_text(json.dumps({
            "started_at_utc": datetime.now(timezone.utc).isoformat(), "dataset": str(dataset),
            "benchmark_role": "development_diagnostic_not_untouched_TEST",
            "configuration": "B", "retrieval_top_k": 20, "generation_top_k": 5,
            "gold_used_for_gate_or_prompt": False, "input_hashes": input_hashes(dataset),
            "runtime": json.loads(Path("models/local_qwen35_manifest.json").read_text())},
            ensure_ascii=False, indent=2) + "\n")
    path = directory / "retrieval.jsonl"
    completed = rows(path) if path.exists() else []
    validate_prefix(completed, questions)
    if len(completed) == len(questions):
        checksum = directory / "retrieval.sha256"
        if checksum.exists() and checksum.read_text().strip() != digest(path):
            raise ValueError("Completed retrieval checkpoint hash changed")
        checksum.write_text(digest(path) + "\n")
        print("Retrieval checkpoint already complete")
        return
    retriever = LegalRetriever(str(INDEX))
    if any(q["corpus_version"] != retriever.hybrid.manifest["corpus_version"] for q in questions):
        raise ValueError("Benchmark corpus version does not match retrieval index")
    for q in questions[len(completed):]:
        started = time.monotonic()
        result = retriever.search(q["question"], configuration="B", top_k=20,
                                  as_of_date=q.get("as_of_date"))
        row = {"question_id": q["question_id"], "retrieval_wall_seconds": time.monotonic() - started,
               "retrieval": result}
        write_audit(path, row)
        print(f"retrieval {q['question_id']}: {result['status']}", flush=True)
    (directory / "retrieval.sha256").write_text(digest(path) + "\n")


def generate(questions, directory, dataset, resume):
    verify_manifest(directory, dataset)
    retrieval_path = directory / "retrieval.jsonl"
    if digest(retrieval_path) != (directory / "retrieval.sha256").read_text().strip():
        raise ValueError("Retrieval checkpoint hash changed")
    retrieval = rows(retrieval_path)
    validate_prefix(retrieval, questions)
    if len(retrieval) != 50:
        raise ValueError("Fresh retrieval must finish all 50 questions before model benchmark")
    path = directory / "answers.jsonl"
    completed = rows(path) if path.exists() else []
    attempts_path = directory / "request_attempts.jsonl"
    attempts = rows(attempts_path) if attempts_path.exists() else []
    if (completed or attempts) and not resume:
        raise ValueError("Generation checkpoint exists; use --resume")
    validate_prefix(completed, questions)
    checksum = directory / "answers.sha256"
    if checksum.exists() and checksum.read_text().strip() != digest(path):
        raise ValueError("Completed generation checkpoint hash changed")
    completed_ids = {row["question_id"] for row in completed}
    orphan_attempts = {row["question_id"] for row in attempts} - completed_ids
    if orphan_attempts:
        raise ValueError(f"Unfinished model attempts require inspection before retry: {sorted(orphan_attempts)}")
    pages = load_pages()
    for question, found in zip(questions[len(completed):], retrieval[len(completed):]):
        result = answer_from_retrieval(
            question["question"], found["retrieval"], pages, live=True,
            question_id=question["question_id"],
            before_generate=lambda attempt: write_audit(attempts_path, attempt))
        result["retrieval_wall_seconds"] = found["retrieval_wall_seconds"]
        result["staged_total_seconds"] = (found["retrieval_wall_seconds"]
                                           + result["elapsed_seconds"]["answer_pipeline"])
        if "_diagnostics" in result:
            write_audit(directory / "generation_debug.jsonl",
                        {"question_id": question["question_id"], **result["_diagnostics"]})
        write_audit(path, public_result(result))
        print(f"generation {question['question_id']}: {result['status']} "
              f"({result['generation_requests']} request)", flush=True)
    (directory / "answers.sha256").write_text(digest(path) + "\n")


def score_question(question, found, answer):
    positive = question["expected_status"] == "answerable"
    groups = [set(group) for group in question["gold_evidence_groups"]]
    ids = [row["chunk_id"] for row in found["retrieval"]["results"]]
    at5 = sum(bool(group.intersection(ids[:5])) for group in groups) / len(groups) if groups else None
    gold = set(question["gold_chunk_ids"])
    recall20 = len(gold.intersection(ids[:20])) / len(gold) if gold else None
    mapping = {e["citation_id"]: e["chunk_id"] for e in answer["evidence"]}
    used_ids = {mapping[c] for c in answer.get("citation_check", {}).get("used_citations", []) if c in mapping}
    cited_coverage = sum(bool(group.intersection(used_ids)) for group in groups) / len(groups) if groups else None
    draft = normalize(" ".join(claim["text"] for claim in answer.get("claims", [])))
    phrases = question.get("required_phrases", [])
    phrase_coverage = sum(" " + normalize(phrase) + " " in " " + draft + " "
                          for phrase in phrases) / len(phrases) if phrases else None
    structural = (answer["status"] == "needs_human_review"
                  and answer.get("citation_check", {}).get("status") == "needs_human_review")
    status_correct = (structural if positive else answer["gate_status"] == question["expected_status"]
                      and answer["generation_requests"] == 0)
    automatic_score = (30 * (at5 or 0) + 30 * (phrase_coverage or 0)
                       + 20 * (cited_coverage or 0) + 20 * structural) if positive else 100 * status_correct
    return {"question_id": question["question_id"], "category": question["category"],
            "question": question["question"], "gold_answer": question["gold_answer"],
            "expected_status": question["expected_status"], "actual_gate": answer["gate_status"],
            "actual_status": answer["status"], "hit_at_5": int(bool(gold.intersection(ids[:5]))) if positive else None,
            "evidence_coverage_at_5": at5 if positive else None, "recall_at_20": recall20 if positive else None,
            "gold_citation_coverage": cited_coverage if positive else None,
            "required_phrase_coverage_proxy": phrase_coverage if positive else None,
            "citation_structure_pass": int(structural), "expected_behavior_pass": int(status_correct),
            "automatic_score_100": round(automatic_score, 2),
            "model_answer": answer.get("review_draft", ""), "reason": answer.get("reason"),
            "model_requests": answer["generation_requests"], "input_tokens": answer.get("input_tokens"),
            "output_tokens": answer.get("usage", {}).get("completion_tokens"),
            "retrieval_seconds": round(found["retrieval_wall_seconds"], 4),
            "generation_seconds": round(answer["elapsed_seconds"].get("generation", 0), 4),
            "staged_total_seconds": round(answer["staged_total_seconds"], 4),
            "gold_chunk_ids": ";".join(question["gold_chunk_ids"]),
            "gold_citations": json.dumps(question["gold_citations"], ensure_ascii=False),
            "human_content_score_0_4": "", "reviewer_decision": "", "reviewer_note": ""}


def report(questions, directory, dataset):
    verify_manifest(directory, dataset)
    for name in ("retrieval", "answers"):
        if digest(directory / (name + ".jsonl")) != (directory / (name + ".sha256")).read_text().strip():
            raise ValueError(f"{name} checkpoint hash changed")
    found, answers = rows(directory / "retrieval.jsonl"), rows(directory / "answers.jsonl")
    validate_prefix(found, questions)
    validate_prefix(answers, questions)
    if len(found) != 50 or len(answers) != 50:
        raise ValueError("Report requires 50 retrieval and 50 answer records")
    scored = [score_question(q, r, a) for q, r, a in zip(questions, found, answers)]
    positives = [r for r in scored if r["expected_status"] == "answerable"]
    negatives = [r for r in scored if r["expected_status"] != "answerable"]
    summary = {"status": "DEVELOPMENT_BENCHMARK_AUTOMATIC_SCORES_NOT_LEGAL_ACCEPTANCE",
               "questions": 50, "answerable_questions": len(positives), "negative_questions": len(negatives),
               "model_requests": sum(a["generation_requests"] for a in answers),
               "answer_status_counts": dict(Counter(a["status"] for a in answers)),
               "retrieval_hit_at_5": sum(r["hit_at_5"] for r in positives) / len(positives),
               "retrieval_recall_at_20": sum(r["recall_at_20"] for r in positives) / len(positives),
               "all_evidence_at_5": sum(r["evidence_coverage_at_5"] == 1 for r in positives),
               "negative_behavior_pass": sum(r["expected_behavior_pass"] for r in negatives),
               "mean_automatic_score_positive": sum(r["automatic_score_100"] for r in positives) / len(positives),
               "mean_automatic_score_all": sum(r["automatic_score_100"] for r in scored) / 50,
               "latency_seconds": {stage: latency_summary(values) for stage, values in {
                   "fresh_retrieval": [r["retrieval_seconds"] for r in scored],
                   "generation": [r["generation_seconds"] for r in scored if r["generation_seconds"] > 0],
                   "staged_total": [r["staged_total_seconds"] for r in scored]}.items()},
               "semantic_quality": "needs_independent_source_review", "human_reviewed": 0,
               "legal_validity": "unverified", "gold_used_for_prompt_or_gate": False}
    with (directory / "scores_50.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(scored[0]))
        writer.writeheader()
        writer.writerows(scored)
    (directory / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    lines = ["# Kết quả benchmark 50 câu", "", "Điểm tự động là chỉ báo kỹ thuật; chưa phải điểm đúng pháp lý.",
             "", "Câu có đáp án: 30 điểm bao phủ nhóm nguồn Top-5 + 30 điểm cụm từ bắt buộc trong claim "
             "+ 20 điểm nguồn gold được dẫn + 20 điểm cấu trúc citation/quote. Câu cần chặn: "
             "100 nếu đúng trạng thái và không gọi sinh, ngược lại 0. Không so điểm nhóm âm tính với độ đúng câu trả lời.",
             "", "| ID | Câu hỏi | Gate / kết quả | Điểm tự động /100 | Thời gian tổng theo giai đoạn (s) |",
             "|---|---|---|---:|---:|"]
    for r in scored:
        lines.append(f"| {r['question_id']} | {r['question'].replace('|', '/')} | {r['actual_gate']} / "
                     f"{r['actual_status']} | {r['automatic_score_100']} | {r['staged_total_seconds']} |")
    (directory / "scores_50.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("evaluation/legal_benchmark_50.jsonl"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--stage", choices=["retrieve", "generate", "report"], required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    questions = load_dataset(args.dataset)
    if args.stage == "retrieve":
        retrieve(questions, args.output_dir, args.dataset, args.resume)
    elif args.stage == "generate":
        generate(questions, args.output_dir, args.dataset, args.resume)
    else:
        report(questions, args.output_dir, args.dataset)


if __name__ == "__main__":
    main()
