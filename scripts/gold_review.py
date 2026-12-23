#!/usr/bin/env python3
"""Prepare a source review sheet and apply complete owner decisions to draft gold."""

import argparse
import csv
import hashlib
import json
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "evaluation/gold_questions_draft.jsonl"
SHEET = ROOT / "evaluation/gold_review_sheet_20261024.csv"
REVIEWED = ROOT / "evaluation/gold_questions_reviewed.jsonl"


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def digest(row):
    canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()


def review_fields(row, chunks, files):
    evidence = [chunks[cid] for cid in row["gold_chunk_ids"]]
    source = sorted({f"{files[span['file_id']]['raw_relative_path']}#page={span['page_number']}"
                     for chunk in evidence for span in chunk["source_spans"]})
    return {"question_id": row["question_id"], "split": row["split"],
            "query_type": row["query_type"], "question": row["question"],
            "answerability": row["answerability"],
            "gold_chunk_ids": ", ".join(row["gold_chunk_ids"]),
            "gold_evidence_groups": json.dumps(row["gold_evidence_groups"], ensure_ascii=False),
            "source_paths_pages": "\n".join(source),
            "gold_text_preview": "\n---\n".join(chunk["text"][:700] for chunk in evidence),
            "draft_record_sha256": digest(row)}


def prepare(draft=DRAFT, sheet=SHEET):
    if sheet.exists():
        raise FileExistsError(sheet)
    gold = rows(draft)
    chunks = {row["chunk_id"]: row for row in rows(ROOT / "data/processed/chunks_legal.jsonl")}
    files = {row["file_id"]: row for row in rows(ROOT / "data/manifests/files.jsonl")}
    fieldnames = ["question_id", "split", "query_type", "question", "answerability",
                  "gold_chunk_ids", "gold_evidence_groups", "source_paths_pages",
                  "gold_text_preview", "draft_record_sha256", "reviewer_decision", "reviewer_name", "reviewer_note"]
    with sheet.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        for row in gold:
            writer.writerow({**review_fields(row, chunks, files),
                             "reviewer_decision": "", "reviewer_name": "", "reviewer_note": ""})
    print(f"review_questions={len(gold)} sheet={sheet}")


def apply(draft=DRAFT, sheet=SHEET, reviewed=REVIEWED, expected_count=100):
    if reviewed.exists():
        raise FileExistsError(reviewed)
    gold = rows(draft)
    chunks = {row["chunk_id"]: row for row in rows(ROOT / "data/processed/chunks_legal.jsonl")}
    files = {row["file_id"]: row for row in rows(ROOT / "data/manifests/files.jsonl")}
    with sheet.open(newline="", encoding="utf-8-sig") as stream:
        decisions = list(csv.DictReader(stream))
    if len(gold) != expected_count or len(decisions) != len(gold):
        raise ValueError(f"Review sheet must have exactly {expected_count} questions")
    by_id = {row["question_id"]: row for row in decisions}
    if len(by_id) != len(decisions) or set(by_id) != {row["question_id"] for row in gold}:
        raise ValueError("Review sheet IDs are missing or duplicated")
    approved = []
    for row in gold:
        decision = by_id[row["question_id"]]
        if any(decision.get(key) != value for key, value in review_fields(row, chunks, files).items()):
            raise ValueError(f"Draft gold or review sheet changed outside decision fields: {row['question_id']}")
        if decision["reviewer_decision"].strip().lower() != "approved":
            raise ValueError(f"Gold question needs approval or revision: {row['question_id']}")
        if not decision.get("reviewer_name", "").strip():
            raise ValueError(f"Gold question has no reviewer name: {row['question_id']}")
        approved.append({**row, "review_status": "approved", "reviewed_on": date.today().isoformat(),
                         "review_source": "owner_gold_review_sheet", "reviewer_name": decision["reviewer_name"].strip(),
                         "review_note": decision["reviewer_note"]})
    reviewed.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
                                for row in approved))
    print(f"approved={len(approved)} reviewed_gold={reviewed}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "apply"])
    parser.add_argument("--draft", type=Path, default=DRAFT)
    parser.add_argument("--sheet", type=Path, default=SHEET)
    parser.add_argument("--reviewed", type=Path, default=REVIEWED)
    parser.add_argument("--expected-count", type=int, default=100)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.draft, args.sheet)
    else:
        apply(args.draft, args.sheet, args.reviewed, args.expected_count)


if __name__ == "__main__":
    main()
