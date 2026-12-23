"""Create readable outputs and policy notes without changing benchmark scores or gold."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


def load_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def build(directory):
    questions = load_rows(Path("evaluation/legal_benchmark_50.jsonl"))
    answers = load_rows(directory / "answers.jsonl")
    with (directory / "scores_50.csv").open(encoding="utf-8-sig", newline="") as stream:
        scores = list(csv.DictReader(stream))
    assert len(questions) == len(answers) == len(scores) == 50
    assert [q["question_id"] for q in questions] == [a["question_id"] for a in answers] == [s["question_id"] for s in scores]
    summary = json.loads((directory / "summary.json").read_text())
    assert summary["model_requests"] == sum(a["generation_requests"] for a in answers)
    lines = ["# Đọc câu hỏi và đáp án thực của 50 câu benchmark", "",
        "Pipeline v17; không dùng cache đáp án. Điểm là proxy lịch sử, không phải tỷ lệ chính xác pháp lý. "
        "Năm nhãn cần làm rõ cũ được phân tích riêng trong policy_review.md. Bản nháp vẫn cần người đọc đối chiếu.", ""]
    policy_rows, temporal_rows = [], []
    for question, answer, score in zip(questions, answers, scores):
        qid = question["question_id"]
        usage = answer.get("usage", {})
        input_usage = usage.get("prompt_tokens", "chưa có" if answer["generation_requests"] else 0)
        output_usage = usage.get("completion_tokens", "chưa có" if answer["generation_requests"] else 0)
        lines += [f"## {qid} — {question['category']}", "", question["question"], "",
            f"- Nhãn lịch sử: `{question['expected_status']}`. Gate / kết quả: `{answer['gate_status']}` / `{answer['status']}`.",
            f"- Điểm proxy lịch sử: {score['automatic_score_100']}/100; request: {answer['generation_requests']}; "
            f"thời gian staged: {score['staged_total_seconds']} giây.",
            f"- Input/output token đã được server trả về: {input_usage} / {output_usage}.", ""]
        if answer.get("scope_notice"):
            lines += ["**Phạm vi giả định:** " + answer["scope_notice"], ""]
        if answer["status"] == "needs_human_review":
            lines += ["**Bản nháp được phục vụ:**", "", answer["review_draft"], ""]
        elif answer["status"] == "partial_review":
            lines += ["**Chỉ có các phần sau; chưa có câu trả lời đầy đủ:**", ""]
            for part in answer.get("review_parts", []):
                lines += [part["text"], ""]
        else:
            lines += ["**Chưa có bản nháp hợp lệ.** Lý do: " + str(answer.get("reason")), ""]
        errors = [f"{batch['batch_id']}: {batch['error']}" for batch in answer.get("batches", []) if batch.get("error")]
        if errors:
            lines += ["**Lỗi từng lượt:** " + "; ".join(errors), ""]
        if question["expected_status"] == "answerable":
            lines += ["**Đáp án tham chiếu theo corpus:**", "", question["gold_answer"], ""]
        else:
            lines += ["**Tiêu chí lịch sử:** " + question["gold_answer"], ""]
        lines += ["**Nguồn đã kiểm:**", ""]
        for source in answer["evidence"]:
            pages = ", ".join(dict.fromkeys(f"{span['source_file']} — trang {span['page']}" for span in source["source_spans"]))
            lines += [f"- [{source['citation_id']}] {source['document_number']}, Điều {source['article']}, "
                      f"khoản {source.get('clause') or 'toàn Điều'}; `{source['chunk_id']}`. {pages}"]
        if not answer["evidence"]:
            lines += ["- Không có nguồn qua cổng cho phạm vi yêu cầu."]
        lines += [""]
        if question["expected_status"] == "needs_clarification":
            candidate_count = sum(s.get("chunk_type") != "article_intro" for s in answer["evidence"])
            controls = (answer["status"] == "needs_human_review" and answer["gate_status"] == "answerable"
                and answer.get("answer_scope") == "conditional_sources_only" and bool(answer.get("scope_notice"))
                and bool(answer.get("conditional_context")) and answer["coverage"]["source_processing_complete"]
                and answer["generation_requests"] == candidate_count
                and answer.get("assembly", {}).get("strategy") == "ordered_model_sections"
                and "synthesis" not in answer)
            policy_rows.append({"question_id": qid, "historical_score": float(score["automatic_score_100"]),
                "status": answer["status"], "candidate_count": candidate_count,
                "model_requests": answer["generation_requests"], "conditional_controls_pass": bool(controls),
                "content_quality": "not_scored_without_reviewed_conditional_gold"})
        if question["expected_status"] == "temporal_verification_required":
            temporal_rows.append({"question_id": qid, "actual_gate": answer["gate_status"],
                "reason": answer.get("reason"), "model_requests": answer["generation_requests"],
                "historical_gate_match": answer["gate_status"] == question["expected_status"]})
    (directory / "answers_50.md").write_text("\n".join(lines) + "\n")
    policy = {"conditional_cases": policy_rows, "temporal_cases": temporal_rows,
        "conditional_controls_pass_count": sum(r["conditional_controls_pass"] for r in policy_rows),
        "legacy_labels_unchanged": True, "new_conditional_content_score": None,
        "date_handling_caveat": "Q045 has explicit10/11/2026; current regex treats còn hiệu lực không as current and conflicts with that date. Retained without tuning."}
    (directory / "policy_review.json").write_text(json.dumps(policy, ensure_ascii=False, indent=2) + "\n")
    notes = ["# Đánh giá riêng chính sách hiện tại", "",
        "Gold lịch sử có 40 câu có đáp án, 5 câu hiệu lực và 5 câu yêu cầu làm rõ. "
        "Yêu cầu mới cho phép năm câu cuối có nguồn đi tới model theo giả định. Vì vậy không đổi gold/điểm lịch sử "
        "và không coi điểm 0 do thay chính sách là tỷ lệ trả lời sai. Chỉ kiểm soát luồng/nguồn dưới đây; chưa chấm nội dung mới.", "",
        "| Câu | Nguồn ứng viên | Request | Kết quả | Kiểm soát giả định |", "|---|---:|---:|---|---|"]
    for row in policy_rows:
        notes.append(f"| {row['question_id']} | {row['candidate_count']} | {row['model_requests']} | {row['status']} | "
                     + ("PASS" if row["conditional_controls_pass"] else "Chưa đạt đầy đủ") + " |")
    notes += ["", "## Hiệu lực và thời điểm", "",
        "| Câu | Gate thực tế | Request | Khớp nhãn lịch sử |", "|---|---|---:|---|"]
    for row in temporal_rows:
        notes.append(f"| {row['question_id']} | {row['actual_gate']} | {row['model_requests']} | {row['historical_gate_match']} |")
    notes += ["", "Q045 có ngày 10/11/2026 được nêu rõ. Mẫu ‘còn hiệu lực không’ của pipeline hiện tại lại suy ra "
        "hiện nay, tạo mâu thuẫn với ngày đó. Đây là hạn chế xử lý thời điểm được giữ nguyên trong benchmark; "
        "không phải thay đổi có chủ ý của chính sách trả lời theo giả định. Không sửa câu hỏi, ngày, gate hoặc model giữa lượt chạy.", "",
        "PASS của kiểm soát giả định không chứng minh đã trả lời đầy đủ hoặc suy luận đúng. "
        "Không có điểm nội dung do người duyệt cho năm câu này, không tạo điểm chính xác mới bằng cách gán lại nhãn sau khi xem kết quả.", ""]
    (directory / "policy_review.md").write_text("\n".join(notes))
    previous = Path("data/reports/legal_benchmark_50_20261126_local_v17/summary.json")
    if previous.exists():
        old = json.loads(previous.read_text())
        comparison = ["# So với lượt detailed ngày 26/11/2026", "",
            "Cùng bộ 50 câu cố định và corpus. Cả 22 đầu vào đóng băng giống lượt trước; không thay code, model hoặc chính sách generation/gate. Khác biệt latency chưa được kiểm soát thành thí nghiệm tải máy. "
            "Các điểm là proxy; parent/child citation coverage không chứng minh nội dung đầy đủ.", "",
            "| Chỉ số | Trước | Hiện tại v17 |", "|---|---:|---:|"]
        for key in ["questions", "model_requests", "all_selected_gold_groups", "served_structural_drafts",
                    "mean_automatic_score_positive", "negative_behavior_pass"]:
            comparison.append(f"| {key} | {old[key]} | {summary[key]} |")
        comparison += ["", "Nhãn cần làm rõ cũ không còn là mục tiêu cho năm câu có nguồn. "
            "Xem policy_review.md để phân biệt thay đổi có chủ ý với lỗi/hạn chế. "
            "Benchmark 10/11 dùng Top-5/384 token là luồng khác, không so trực tiếp điểm hoặc tốc độ.", ""]
        (directory / "comparison_previous.md").write_text("\n".join(comparison))
    report = directory / "benchmark_report.md"
    report.write_text(report.read_text() + "\n## Đọc chi tiết\n\n"
        "- [Toàn bộ câu hỏi và đáp án thực](answers_50.md)\n"
        "- [Chính sách giả định và hạn chế thời điểm](policy_review.md)\n"
        "- [So với lượt detailed trước](comparison_previous.md)\n")
    print(json.dumps({"questions": 50, "status_counts": dict(Counter(a["status"] for a in answers)),
                      "conditional_controls": policy["conditional_controls_pass_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
