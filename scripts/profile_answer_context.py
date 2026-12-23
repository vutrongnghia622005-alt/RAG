#!/usr/bin/env python3
"""Compare prompt token counts on saved evidence without requesting generation."""

import argparse
import json
from pathlib import Path

from src.generation.legal_answer import build_evidence, load_pages, prepare_context
from src.retrieval.legal_filters import parse_filters


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    directory = Path(args.output_dir)
    directory.mkdir(parents=True, exist_ok=False)
    pages = load_pages()
    questions = {row["question_id"]: row["question"]
                 for row in rows("evaluation/legal_benchmark_50.jsonl")}
    samples = []
    for row in rows("data/reports/legal_benchmark_50_20261110_v1/retrieval.jsonl"):
        question = questions[row["question_id"]]
        samples.append((row["question_id"], question,
                        build_evidence(row["retrieval"], pages, question=question), "revalidated_retrieval"))
    # These audited broad questions are for prompt-size comparison, not new source acceptance.
    audits = rows("data/reports/local_rag_queries.jsonl")
    for name, phrase in (("broad_certificate", "chưa có giấy tờ về đất"),
                         ("broad_transfer", "bị hạn chế hoặc không được chuyển nhượng")):
        answer = next(row for row in reversed(audits) if phrase in row.get("question", ""))
        question = answer["question"]
        samples.append((name, question, {
            "question": question, "status": "ok", "reason": None,
            "corpus_version": answer["corpus_version"], "configuration": "B",
            "filters": parse_filters(question), "evidence": answer["evidence"],
            "rejected": answer.get("rejected", []), "missing_groups": [],
            "required_groups_checked": False, "locator_matches": None,
        }, "audited_evidence_replay"))
    measurements = []
    for question_id, question, evidence, provenance in samples:
        original = prepare_context(question, evidence, allow_broad_questions=True)
        compact = prepare_context(question, evidence, allow_broad_questions=True, compact_context=True)
        record = {"question_id": question_id, "evidence_origin": provenance,
                  "original_status": original["status"], "compact_status": compact["status"],
                  "original_tokens": original.get("input_tokens"),
                  "compact_tokens": compact.get("input_tokens"),
                  "evidence_count": len(evidence["evidence"])}
        if original.get("messages") and compact.get("messages"):
            record["system_prompt_changed"] = original["messages"][0] != compact["messages"][0]
            contents = compact["messages"][1]["content"]
            assert all(source["text"] in contents for source in evidence["evidence"]), question_id
            record["all_source_text_preserved"] = True
            record["tokens_saved"] = original["input_tokens"] - compact["input_tokens"]
        measurements.append(record)
        with (directory / "measurements.jsonl").open("a") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(json.dumps(record, ensure_ascii=False), flush=True)
    measured = [row for row in measurements if row.get("tokens_saved") is not None]
    original_total = sum(row["original_tokens"] for row in measured)
    compact_total = sum(row["compact_tokens"] for row in measured)
    summary = {"samples": len(measurements), "measured_prompts": len(measured),
               "original_tokens_total": original_total, "compact_tokens_total": compact_total,
               "reduction_fraction": 1 - compact_total / original_total if original_total else None,
               "source_text_preserved_prompts": sum(row.get("all_source_text_preserved", False)
                                                     for row in measurements),
               "generation_requests": 0, "scope": "prompt size and text preservation only"}
    (directory / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
