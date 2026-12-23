#!/usr/bin/env python3
"""Freeze a configuration from a full, reviewed DEV evaluation before TEST."""

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, required=True)
    parser.add_argument("--dev-report", type=Path, required=True)
    parser.add_argument("--configuration", choices="ABCD", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Frozen config output already exists")
    gold = [json.loads(line) for line in args.gold.read_text().splitlines()]
    if len(gold) != 100 or any(
        row.get("review_status") != "approved"
        or row.get("review_source") != "owner_gold_review_sheet"
        or not row.get("reviewer_name") or not row.get("reviewed_on")
        or row.get("corpus_version") != gold[0]["corpus_version"]
        for row in gold
    ):
        parser.error("Gold needs 100 source-reviewed questions from one corpus")
    report = json.loads(args.dev_report.read_text())
    dev_ids = {row["question_id"] for row in gold if row["split"] == "dev"}
    test_ids = {row["question_id"] for row in gold if row["split"] == "test"}
    if (len(dev_ids) != 60 or len(test_ids) != 40 or not dev_ids.isdisjoint(test_ids) or
            report.get("status") != "REVIEWED_EVALUATION" or report.get("split") != "dev" or
            set(report.get("selected_question_ids", [])) != dev_ids or
            report.get("gold_sha256") != sha256(args.gold) or
            report.get("corpus_version") != gold[0]["corpus_version"] or
            set(report.get("configurations", {})) != set("ABCD") or
            any(summary.get("questions") != 60 for summary in report["configurations"].values())):
        parser.error("DEV report must compare A/B/C/D on all 60 approved DEV questions")
    frozen = {"status": "frozen_after_approved_dev", "configuration": args.configuration,
              "corpus_version": gold[0]["corpus_version"], "gold_sha256": sha256(args.gold),
              "dev_report_path": str(args.dev_report), "dev_report_sha256": sha256(args.dev_report),
              "rrf_k": 60}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(frozen, ensure_ascii=False, indent=2) + "\n")
    print(f"frozen_configuration={args.configuration} output={args.output}")


if __name__ == "__main__":
    main()
