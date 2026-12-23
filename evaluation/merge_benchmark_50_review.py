#!/usr/bin/env python3
"""Join an independent AI content review without changing automatic or human scores."""

import argparse
import csv
import hashlib
import json
from pathlib import Path


def record_digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    args = parser.parse_args()
    with (args.run_dir / "scores_50.csv").open(encoding="utf-8-sig", newline="") as stream:
        scores = list(csv.DictReader(stream))
    answers = {row["question_id"]: row for row in (
        json.loads(x) for x in (args.run_dir / "answers.jsonl").read_text().splitlines())}
    reviews = [json.loads(x) for x in args.review.read_text().splitlines() if x.strip()]
    by_id = {row["question_id"]: row for row in reviews}
    if (len(scores) != 50 or len(reviews) != 50 or len(by_id) != 50
            or set(by_id) != set(answers) or set(by_id) != {row["question_id"] for row in scores}):
        raise ValueError("Review must match exactly the same 50 answer IDs")
    for row in scores:
        review = by_id[row["question_id"]]
        if (review.get("reviewer_type") != "independent_AI_not_human"
                or review.get("answer_record_sha256") != record_digest(answers[row["question_id"]])
                or type(review.get("ai_content_score_0_4")) is not int
                or not 0 <= review["ai_content_score_0_4"] <= 4
                or (review.get("ai_raw_content_score_0_4") is not None
                    and (type(review["ai_raw_content_score_0_4"]) is not int
                         or not 0 <= review["ai_raw_content_score_0_4"] <= 4))):
            raise ValueError(f"Review has an invalid score, type or answer hash: {row['question_id']}")
        row.update({key: review.get(key) for key in (
            "ai_content_score_0_4", "ai_raw_content_score_0_4", "ai_verdict", "ai_reason", "raw_reason", "reviewer_type")})
    target = args.run_dir / "scores_50_with_ai_review.csv"
    if target.exists():
        raise FileExistsError("Reviewed score table already exists; refusing overwrite")
    with target.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(scores[0]))
        writer.writeheader()
        writer.writerows(scores)
    positive = [row for row in scores if row["expected_status"] == "answerable"]
    negative = [row for row in scores if row["expected_status"] != "answerable"]
    raw = [row["ai_raw_content_score_0_4"] for row in positive if row["ai_raw_content_score_0_4"] is not None]
    summary = {"method": "independent_AI_source_comparison_not_human_legal_approval",
               "scored_questions": 50, "answerable_questions": len(positive),
               "mean_ai_served_content_0_4": sum(row["ai_content_score_0_4"] for row in positive) / len(positive),
               "ai_served_content_ge3": sum(row["ai_content_score_0_4"] >= 3 for row in positive),
               "ai_served_content_4": sum(row["ai_content_score_0_4"] == 4 for row in positive),
               "ai_raw_scored_questions": len(raw),
               "mean_ai_raw_content_0_4": sum(raw) / len(raw) if raw else None,
               "ai_raw_content_ge3": sum(score >= 3 for score in raw),
               "ai_raw_content_4": sum(score == 4 for score in raw),
               "negative_control_4": sum(row["ai_content_score_0_4"] == 4 for row in negative),
               "human_reviewed": 0,
               "merge_code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "review_sha256": hashlib.sha256(args.review.read_bytes()).hexdigest()}
    (args.run_dir / "ai_review_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    lines = ["# Bảng điểm 50 câu: tự động và AI đối chiếu nguồn", "",
             "Điểm AI là đánh giá tham khảo theo nguồn, chưa được người duyệt pháp lý. "
             "Điểm nội dung chỉ chấm câu được phục vụ; raw score là chẩn đoán riêng của claim JSON trước bộ kiểm tra. "
             "Câu có đáp án nhưng chỉ trả tra cứu nhận 0 nội dung; câu cần chặn chấm hành vi điều khiển riêng.", "",
             "| ID | Tự động /100 | Nội dung phục vụ AI /4 | Raw AI /4 | Nhận xét AI |",
             "|---|---:|---:|---:|---|"]
    for row in scores:
        lines.append(f"| {row['question_id']} | {row['automatic_score_100']} | {row['ai_content_score_0_4']} | "
                     f"{row['ai_raw_content_score_0_4'] if row['ai_raw_content_score_0_4'] is not None else '—'} | "
                     f"{row['ai_reason'].replace('|', '/').replace(chr(10), ' ')} |")
    (args.run_dir / "scores_50_with_ai_review.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
