#!/usr/bin/env python3
"""Check every scanned page's provenance; never equate hashes with visual review."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

from clean_legal_data import ROOT, SCAN_IDS, clean


DATA = ROOT / "data"
OUTPUT = DATA / "review/ocr_page_audit.jsonl"
REPORT = DATA / "reports/ocr_full_audit.md"


def rows(path):
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def sha256(value):
    return hashlib.sha256(value).hexdigest()


def write(path, content):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def main():
    files = [file for file in rows(DATA / "manifests/files.jsonl")
             if file["document_id"] in SCAN_IDS]
    if len(files) != 9 or sum(file["page_count"] for file in files) != 898:
        raise ValueError("Expected nine scanned PDFs and 898 pages")
    pages = {(page["file_id"], page["page_number"]): page
             for page in rows(DATA / "interim/pages_clean.jsonl")}
    corrections = {(item["file_id"], item["page_number"]): item
                   for item in rows(DATA / "review/ocr_corrections.jsonl")}
    if not corrections:
        raise ValueError("Correction manifest is empty")
    sample = {(item["file_id"], item["page_number"]): item
              for item in rows(DATA / "review/ocr_review_sample.jsonl")}
    owner_rows = rows(DATA / "review/ocr_owner_review_2026-10-24.jsonl")
    owner_review = {(item["file_id"], item["page_number"]): item for item in owner_rows}
    if len(owner_rows) != 898 or len(owner_review) != 898:
        raise ValueError("Expected 898 unique owner attestation page keys")
    pending_sample = {key for key, item in sample.items()
                      if item.get("review_status") == "pending_manual_review"
                      and item.get("review_decision") in (None, "")}
    visual_findings = {(item["file_id"], item["page_number"]): item
                       for item in rows(DATA / "review/ocr_visual_findings.jsonl")}
    crosscheck = json.loads((DATA / "review/ocr_crosscheck_attempt.json").read_text(encoding="utf-8"))
    if (crosscheck["pages_attempted"], crosscheck["pages_failed"],
            crosscheck["pages_with_text"]) != (898, 898, 0):
        raise ValueError("Cross-check attempt summary changed")
    audited = []
    for file in files:
        file_id = file["file_id"]
        source = ROOT / file["raw_relative_path"]
        if sha256(source.read_bytes()) != file["sha256"]:
            raise ValueError(f"Source PDF hash mismatch: {file_id}")
        with pdfplumber.open(source) as pdf:
            if len(pdf.pages) != file["page_count"]:
                raise ValueError(f"Source PDF page count mismatch: {file_id}")
        original = rows(DATA / "interim/ocr_cache" / f"{file_id}.jsonl")
        corrected_path = DATA / "interim/ocr_corrected_cache" / f"{file_id}.jsonl"
        corrected = rows(corrected_path) if corrected_path.exists() else original
        for label, records in (("original", original), ("corrected", corrected)):
            numbers = [record["page_number"] for record in records]
            if sorted(numbers) != list(range(1, file["page_count"] + 1)):
                raise ValueError(f"{label} OCR page coverage mismatch: {file_id}")
        original = {record["page_number"]: record for record in original}
        corrected = {record["page_number"]: record for record in corrected}
        for number in range(1, file["page_count"] + 1):
            key = (file_id, number)
            before, after = original[number], corrected[number]
            item = corrections.get(key)
            page = pages[key]
            attestation = owner_review.get(key)
            if (not attestation or attestation["source_sha256"] != file["sha256"]
                    or attestation.get("review_basis") != "project_owner_corpus_wide_statement_2026-10-24"
                    or attestation.get("individual_page_decision_recorded") is not False):
                raise ValueError(f"Owner attestation provenance mismatch: {key}")
            if not before.get("text", "").strip() or before.get("error"):
                raise ValueError(f"Missing/failed OCR: {key}")
            for record in (before, after):
                if record.get("text_sha256") != sha256(record["text"].encode()):
                    raise ValueError(f"OCR text hash mismatch: {key}")
            if attestation.get("current_corrected_text_sha256_at_recording") != after["text_sha256"]:
                raise ValueError(f"OCR changed after owner attestation was recorded: {key}")
            if item:
                if (item["source_file_sha256"] != file["sha256"]
                        or item["ocr_page_text_sha256_before"] != before["text_sha256"]
                        or item["ocr_page_text_sha256_after"] != after["text_sha256"]
                        or not item["before"] or before["text"].count(item["before"]) != 1
                        or before["text"].replace(item["before"], item["after"], 1) != after["text"]
                        or after.get("correction_ids_applied") != [item["correction_id"]]):
                    raise ValueError(f"Unverified OCR correction: {key}")
            elif after != before:
                raise ValueError(f"Unlogged OCR change: {key}")
            if page["text"] != clean(after["text"]):
                raise ValueError(f"Clean page differs from corrected OCR: {key}")
            owner_status = "attested_current_text"
            if attestation["reviewed_ocr_text_sha256"] != after["text_sha256"]:
                snapshot_name = attestation.get("reviewed_snapshot_relative_path")
                if not snapshot_name:
                    raise ValueError(f"Owner attestation no longer matches current OCR: {key}")
                snapshot = (ROOT / snapshot_name).resolve()
                if not snapshot.is_relative_to(ROOT) or not snapshot.is_file():
                    raise ValueError(f"Owner attestation snapshot missing: {key}")
                matches = [row for row in rows(snapshot) if row["page_number"] == number]
                if (len(matches) != 1 or matches[0]["text_sha256"] != attestation["reviewed_ocr_text_sha256"]
                        or sha256(matches[0]["text"].encode()) != matches[0]["text_sha256"]):
                    raise ValueError(f"Owner attestation prior text mismatch: {key}")
                owner_status = "attested_prior_text"
            risk = []
            if before.get("confidence") is None or before["confidence"] < 0.8:
                risk.append("low_or_missing_confidence")
            if not before.get("ocr_engine") or not before.get("ocr_revision"):
                risk.append("missing_ocr_provenance")
            if len(after["text"].strip()) < 80:
                risk.append("short_text")
            if "\ufffd" in after["text"]:
                risk.append("replacement_character")
            if re.search(r"[\u0400-\u052f]", after["text"]):
                risk.append("unexpected_cyrillic")
            if item:
                risk.append("targeted_correction_only")
            if key in pending_sample:
                risk.append("sample_decision_not_recorded")
            if owner_status == "attested_prior_text":
                risk.append("owner_attestation_prior_text")
            if key in visual_findings:
                finding = visual_findings[key]
                if (finding.get("finding_status") == "correction_applied_pending_full_text_review"
                        and finding.get("correction_id") != (item or {}).get("correction_id")):
                    raise ValueError(f"Visual finding correction mismatch: {key}")
                risk.append("visual_defect_confirmed")
            audited.append({
                "file_id": file_id, "document_id": file["document_id"],
                "page_number": number, "page_id": page["page_id"],
                "source_relative_path": file["raw_relative_path"],
                "source_sha256": file["sha256"],
                "ocr_text_sha256": before["text_sha256"],
                "corrected_text_sha256": after["text_sha256"],
                "correction_id": item["correction_id"] if item else None,
                "ocr_confidence": before.get("confidence"),
                "risk_reasons": risk,
                "machine_integrity_status": "pass",
                "owner_review_status": owner_status,
                "full_text_visual_review_status": (
                    "corrected_defect_review_incomplete"
                    if key in visual_findings and visual_findings[key].get("finding_status") == "correction_applied_pending_full_text_review"
                    else "defect_found_review_incomplete" if key in visual_findings else "not_verified"
                ),
            })
    if len(audited) != 898 or set(owner_review) != {
            (row["file_id"], row["page_number"]) for row in audited} or set(corrections) != {
            (row["file_id"], row["page_number"]) for row in audited if row["correction_id"]}:
        raise ValueError("OCR audit coverage mismatch")
    counts = Counter(reason for row in audited for reason in row["risk_reasons"])
    owner_counts = Counter(row["owner_review_status"] for row in audited)
    by_doc = Counter(row["document_id"] for row in audited)
    content = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in audited)
    write(OUTPUT, content)
    report = ("# Đối chiếu OCR toàn bộ trang: kiểm máy và phạm vi kiểm ảnh\n\n"
              "- 9 PDF scan, 898/898 trang có bản ghi kiểm nguồn PDF, số trang, hash OCR, cache sửa, manifest sửa và chữ `pages_clean`. Các phép kiểm máy đều PASS.\n"
              f"- {len(corrections)} trang có sửa OCR đúng vị trí đã đối chiếu ảnh; chưa có biên bản kiểm độc lập toàn văn các trang này.\n"
              f"- Project Owner xác nhận đã so từng dòng OCR với ảnh cho 898 trang; xem `data/reports/ocr_owner_attestation_2026-10-24.md`. Bản chụp xác nhận khớp 897 trang hiện tại; 1 trang đã đổi một dòng sau xác nhận và QA kiểm dòng sửa. Đây là xác nhận chung mở rộng thành khóa trang, không phải 898 quyết định riêng. QA độc lập toàn văn: 0/898; {len(pending_sample)}/{len(sample)} trang mẫu chưa có quyết định riêng.\n"
              f"- Trạng thái xác nhận theo hash: {dict(sorted(owner_counts.items()))}.\n"
              "- Đã thử OCR độc lập bằng Apple Vision ở độ phân giải khác, bật sửa ngôn ngữ trên cả 898 trang. Môi trường trả `Failed to create CVPixelBuffer` ở 898/898 trang; 0 trang có chữ. Phép đối chiếu thứ hai là **NOT_VERIFIED** và không được dùng để thay cache hoặc đánh giá độ đúng. Nhật ký tóm tắt ở `data/review/ocr_crosscheck_attempt.json`.\n"
              f"- Cờ rủi ro (có thể cùng xuất hiện trên một trang): {dict(sorted(counts.items()))}.\n"
              f"- Số trang theo văn bản: {dict(sorted(by_doc.items()))}.\n"
              f"- Trang có lỗi đối chiếu ảnh cụ thể: {len(visual_findings)}; đã áp dụng bản sửa ở các vị trí ghi trong manifest. Xem `data/review/ocr_visual_findings.jsonl`.\n"
              "- Đầu ra từng trang: `data/review/ocr_page_audit.jsonl`; trường `full_text_visual_review_status` phản ánh bằng chứng kiểm độc lập/từng trang, không phủ nhận xác nhận của Project Owner.\n"
              "- Chạy lại: `python3 scripts/audit_ocr_pages.py`.\n\n"
              "## Điều kiện để hoàn tất đối chiếu toàn văn\n\n"
              "Project Owner đã xác nhận đối chiếu 898 trang. Cần ghi quyết định từng trang hoặc biên bản nghiệm thu có thể truy vết phiên bản; QA độc lập rà các ngoại lệ và vùng rủi ro. Bản sửa OCR phải có manifest/hash trước sau. Không nâng `quality_status` hoặc xuất embedding trước khi chunk và metadata liên quan được duyệt.\n")
    write(REPORT, report)
    print(f"PASS machine integrity: {len(audited)} OCR pages; independent page-level visual verified=0; risk={dict(counts)}")


if __name__ == "__main__":
    main()
