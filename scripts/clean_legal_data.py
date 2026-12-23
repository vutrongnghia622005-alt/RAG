#!/usr/bin/env python3
"""Preserve and stage the supplied legal documents for human-reviewed RAG."""

import hashlib
import json
import re
import shutil
import subprocess
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pdfplumber


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Dataset Luật"
OUT = ROOT / "data"
ARTICLE = re.compile(r"^[ \t]*Điều[ \t]+(\d+[a-zA-Z]?)[ \t]*[.．:][ \t]*([^\n]*)", re.I | re.M)
CHAPTER = re.compile(r"^\s*Chương\s+([IVXLCDM]+|\d+)\s*$", re.I)
NUMBER = re.compile(r"\b(?:\d{1,3}/\d{4}/(?:QH\d+|NĐ-CP|ND-CP))\b", re.I)
SCAN_IDS = {"decree_50_2026", "decree_101_2024", "decree_96_2024",
            "decree_49_2026", "decree_226_2025", "decree_102_2024",
            "decree_102_2024_appendix", "civil_code_2015"}


def nfc(value):
    return unicodedata.normalize("NFC", value)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for piece in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(piece)
    return h.hexdigest()


def digest_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    temporary.replace(path)


def clean(text):
    # Keep line and paragraph boundaries; legal clauses and tables use them.
    text = nfc(text).lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ").replace("\u2028", "\n")
    return text


def document_key(relative):
    name = nfc(str(relative)).lower()
    if "dân sự" in name or "dân su" in name:
        return "civil_code_2015"
    if "đất đai" in name or "đất đái" in name:
        return "land_law_2024"
    if "nhà ở" in name or "nha ở" in name:
        return "housing_law_2023"
    if "102:2024" in name:
        return "decree_102_2024_appendix" if "report" in name else "decree_102_2024"
    if "kinh doanh" in name:
        return "real_estate_law_2023"
    if "43:2024" in name:
        return "amendment_law_43_2024"
    if "254:2025" in name:
        return "resolution_254_2025"
    match = re.search(r"(?:định|định).*?(\d+):([0-9]{4})", name)
    if match:
        return f"decree_{match.group(1)}_{match.group(2)}"
    return "unknown_" + hashlib.sha256(name.encode()).hexdigest()[:12]


def ordered(files):
    def key(path):
        name = nfc(path.name).lower()
        group = document_key(path.relative_to(SOURCE))
        if group == "land_law_2024":
            part = 1 if name.endswith("2024.pdf") else 2 if "2024-2" in name else 3
        elif group == "housing_law_2023":
            part = 1 if "nhà ơ" in name else 2
        elif group == "civil_code_2015":
            part = 1 if "signed" in name else 2
        else:
            part = 1
        return group, part, name
    return sorted(files, key=key)


def read_doc(path):
    result = subprocess.run(
        ["textutil", "-convert", "txt", "-stdout", str(path)],
        check=True, capture_output=True, text=True,
    )
    return result.stdout


def main():
    accepted_path = OUT / "processed/chunks_legal.jsonl"
    if accepted_path.exists() and accepted_path.stat().st_size:
        raise RuntimeError(f"Refusing to overwrite nonempty accepted corpus: {accepted_path}")
    files = ordered([p for p in SOURCE.rglob("*") if p.is_file() and p.suffix.lower() in {".pdf", ".doc"}])
    if len(files) != 17:
        raise SystemExit(f"Expected 17 source files; found {len(files)}")
    manifest, pages_raw, pages_clean, documents, units, review = [], [], [], [], [], []
    for source in files:
        relative = source.relative_to(SOURCE)
        sha = digest(source)
        file_id = "file_" + sha[:16]
        doc_id = document_key(relative)
        raw_path = OUT / "raw" / relative
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        if raw_path.exists() and digest(raw_path) != sha:
            raise RuntimeError(f"Raw source changed; refusing to overwrite: {relative}")
        if not raw_path.exists():
            shutil.copyfile(source, raw_path)
        if digest(raw_path) != sha:
            raise RuntimeError(f"Raw copy mismatch: {relative}")
        method = "textutil" if source.suffix.lower() == ".doc" else "pdfplumber_or_vision_ocr"
        entry = {
            "file_id": file_id, "sha256": sha, "byte_size": source.stat().st_size,
            "original_filename": nfc(source.name), "archive_entry_name": None,
            "source_relative_path": nfc(str(relative)), "raw_relative_path": nfc(str(raw_path.relative_to(ROOT))),
            "document_id": doc_id, "part_id": file_id, "read_method": method,
            "source_kind": "extracted_directory_no_zip_present", "page_count": None,
        }
        if source.suffix.lower() == ".doc":
            converted = OUT / "interim/converted/resolution_254_2025.docx"
            converted.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["textutil", "-convert", "docx", "-output", str(converted), str(source)], check=True)
            page_texts = [(1, read_doc(source), "textutil_doc", None, None, [])]
            entry["page_count"] = None
            entry["page_number_basis"] = "document_text_no_original_pagination"
        else:
            ocr_path = OUT / "interim" / "ocr_cache" / f"{file_id}.jsonl"
            ocr = {}
            if ocr_path.exists():
                for line in ocr_path.open(encoding="utf-8"):
                    if line.strip():
                        row = json.loads(line)
                        ocr[row["page_number"]] = row
            corrected_path = OUT / "interim" / "ocr_corrected_cache" / f"{file_id}.jsonl"
            if corrected_path.exists():
                correction_manifest = OUT / "review/ocr_corrections.jsonl"
                corrections = {(item["file_id"], item["page_number"]): item for item in
                               (json.loads(line) for line in correction_manifest.open(encoding="utf-8") if line.strip())}
                corrected = {row["page_number"]: row for row in
                             (json.loads(line) for line in corrected_path.open(encoding="utf-8") if line.strip())}
                if set(corrected) != set(ocr):
                    raise ValueError(f"Corrected OCR page set changed: {file_id}")
                for number, row in corrected.items():
                    original = ocr[number]
                    if row.get("correction_ids_applied"):
                        item = corrections.get((file_id, number))
                        unchanged = {key: value for key, value in row.items()
                                     if key not in {"text", "text_sha256", "correction_ids_applied"}}
                        if (not item or row["correction_ids_applied"] != [item["correction_id"]]
                                or item["source_file_sha256"] != sha
                                or not item["before"]
                                or original["text"].count(item["before"]) != 1
                                or original["text"].replace(item["before"], item["after"], 1) != row["text"]
                                or digest_text(original["text"]) != item["ocr_page_text_sha256_before"]
                                or digest_text(row["text"]) != item["ocr_page_text_sha256_after"]
                                or unchanged != {key: value for key, value in original.items()
                                                 if key not in {"text", "text_sha256"}}):
                            raise ValueError(f"Unverified OCR correction: {file_id} page {number}")
                    elif row != original:
                        raise ValueError(f"Unlogged OCR correction: {file_id} page {number}")
                    if hashlib.sha256(row["text"].encode("utf-8")).hexdigest() != row.get("text_sha256"):
                        raise ValueError(f"Corrected OCR hash mismatch: {file_id} page {number}")
                ocr = corrected
            page_texts = []
            with pdfplumber.open(source) as pdf:
                entry["page_count"] = len(pdf.pages)
                for index, page in enumerate(pdf.pages, 1):
                    extracted = page.extract_text() or ""
                    blocks = []
                    if len(extracted.strip()) >= 250:
                        blocks = [{"text": line["text"], "bbox": [line["x0"], line["top"],
                                   line["x1"], line["bottom"]], "order": order}
                                  for order, line in enumerate(page.extract_text_lines())]
                    content = ocr.get(index)
                    if doc_id in SCAN_IDS:
                        if content and content.get("text", "").strip() and not content.get("error"):
                            page_texts.append((index, content["text"], "vision_ocr", content.get("confidence"), None, []))
                        else:
                            reason = (content or {}).get("error") or ("empty_ocr_output" if content else "ocr_missing")
                            page_texts.append((index, extracted, "vision_ocr_failed_pdf_fallback", None,
                                               reason, blocks))
                    else:
                        page_texts.append((index, extracted, "pdfplumber", None, None, blocks))
        manifest.append(entry)
        first_text = "\n".join(p[1] for p in page_texts[:3])
        match = NUMBER.search(first_text)
        document_number = match.group(0) if match else None
        if not document_number:
            review.append({"target_type": "document", "target_id": doc_id,
                           "reason": "document_number_unverified", "file_id": file_id})
        for number, text, read_method, confidence, ocr_error, blocks in page_texts:
            page_id = f"{file_id}_p{number:04d}"
            normalized = clean(text)
            looks_empty = len(normalized.strip()) < 80
            signature_only = bool(re.search(r"ký\s+số|ký\s+bởi|signature", normalized, re.I)) and len(normalized.strip()) < 250
            status = "needs_review" if looks_empty or signature_only or read_method.startswith("vision_ocr") else "extracted_unverified"
            common = {"page_id": page_id, "file_id": file_id, "document_id": doc_id,
                      "page_number": number, "page_number_basis": "pdf_physical" if source.suffix.lower() == ".pdf" else "doc_unpaginated",
                      "extraction_method": read_method, "quality_status": status,
                      "ocr_confidence": confidence, "ocr_error": ocr_error}
            pages_raw.append({**common, "text": text, "blocks": blocks})
            pages_clean.append({**common, "text": normalized, "raw_page_id": page_id,
                                "transformations": ["NFC", "line_endings_LF", "NBSP_to_space"]})
            if status == "needs_review":
                review.append({"target_type": "page", "target_id": page_id, "file_id": file_id,
                               "page_number": number,
                               "reason": "ocr_failed:" + str(ocr_error) if ocr_error else "low_text_or_signature_or_ocr_unverified"})
            # Page unit retains every readable character, including preambles and appendices.
            units.append({"unit_id": page_id, "unit_type": "page", "document_id": doc_id,
                          "text": normalized, "source_spans": [{"file_id": file_id,
                          "page_number": number, "clean_char_start": 0,
                          "clean_char_end": len(normalized)}], "quality_status": status})
            chapter = None
            offset = 0
            for line in normalized.splitlines(keepends=True):
                chapter_match = CHAPTER.match(line)
                article_match = ARTICLE.match(line)
                if chapter_match:
                    chapter = chapter_match.group(1)
                    units.append({"unit_id": f"{page_id}_ch_{offset}", "unit_type": "chapter_heading",
                                  "document_id": doc_id, "chapter": chapter, "text": line.rstrip("\n"),
                                  "source_spans": [{"file_id": file_id, "page_number": number,
                                  "clean_char_start": offset, "clean_char_end": offset + len(line.rstrip("\n"))}],
                                  "quality_status": status})
                if article_match:
                    units.append({"unit_id": f"{page_id}_a_{offset}", "unit_type": "article_heading",
                                  "document_id": doc_id, "article_number": article_match.group(1),
                                  "article_title": article_match.group(2).strip(), "chapter_on_page": chapter,
                                  "text": line.rstrip("\n"), "source_spans": [{"file_id": file_id,
                                  "page_number": number, "clean_char_start": offset,
                                  "clean_char_end": offset + len(line.rstrip("\n"))}],
                                  "quality_status": status})
                offset += len(line)
        documents.append({"document_id": doc_id, "version_id": "source_original_unverified",
                          "part_id": file_id, "file_id": file_id, "document_number": document_number,
                          "title": None, "document_type": None, "issued_date": None,
                          "effective_from": None, "effective_to": None, "legal_status": None,
                          "verification_status": "unverified", "quality_status": "needs_review",
                          "appendix_of": "decree_102_2024" if doc_id == "decree_102_2024_appendix" else None,
                          "source_url": None, "downloaded_at": None})
        print(f"{relative}: {entry['page_count'] or 'DOC'} pages", flush=True)

    # Assemble article bodies across physical pages while keeping page offsets.
    page_by_doc = defaultdict(list)
    for page in pages_clean:
        page_by_doc[page["document_id"]].append(page)
    for doc_id, pages in page_by_doc.items():
        current = None
        seen = Counter()
        for page in pages:
            text = page["text"]
            markers = list(ARTICLE.finditer(text))
            boundaries = [(m.start(), m.group(1), m.group(2).strip()) for m in markers]
            boundaries.append((len(text), None, None))
            start = 0
            for boundary, number, title in boundaries:
                if current and boundary > start:
                    segment = text[start:boundary]
                    current["text"] += ("\n" if current["text"] else "") + segment
                    current["source_spans"].append({"file_id": page["file_id"],
                        "page_number": page["page_number"], "clean_char_start": start,
                        "clean_char_end": boundary})
                    if page["quality_status"] == "needs_review":
                        current["quality_status"] = "needs_review"
                if number is not None:
                    seen[number] += 1
                    current = {"unit_id": f"{doc_id}_article_{number}_{seen[number]}",
                               "unit_type": "article_candidate", "document_id": doc_id,
                               "article_number": number, "article_title": title,
                               "text": "", "source_spans": [], "quality_status": "extracted_unverified"}
                    units.append(current)
                start = boundary
        # Preserve headings and body verbatim; candidate boundaries still need review.
    merged = {}
    for part in documents:
        doc_id = part["document_id"]
        if doc_id not in merged:
            merged[doc_id] = {k: v for k, v in part.items() if k not in {"part_id", "file_id"}}
            merged[doc_id]["file_ids"] = []
            merged[doc_id]["document_number_candidates"] = []
        merged[doc_id]["file_ids"].append(part["file_id"])
        if part["document_number"]:
            merged[doc_id]["document_number_candidates"].append(
                {"file_id": part["file_id"], "value": part["document_number"]})
    documents = list(merged.values())
    for document in documents:
        numbers = {candidate["value"] for candidate in document["document_number_candidates"]}
        document["document_number"] = next(iter(numbers)) if len(numbers) == 1 else None
        if len(numbers) > 1:
            review.append({"target_type": "document", "target_id": document["document_id"],
                           "reason": "conflicting_document_numbers", "candidates": sorted(numbers)})
    article_numbers = defaultdict(list)
    for unit in units:
        if unit["unit_type"] == "article_candidate" and unit["article_number"].isdigit():
            article_numbers[unit["document_id"]].append(int(unit["article_number"]))
    sequence_findings = []
    for doc_id, numbers in article_numbers.items():
        if doc_id in {"decree_102_2024_appendix", "decree_226_2025", "amendment_law_43_2024"}:
            continue  # Appendices and amendments do not require consecutive article numbers.
        counts = Counter(numbers)
        core_end = min(numbers)
        for number in sorted(counts):
            if number - core_end > 10:
                break
            core_end = number
        missing = sorted(set(range(min(numbers), core_end + 1)) - counts.keys())
        repeated = {number: count for number, count in sorted(counts.items())
                    if number <= core_end and count > 1}
        outliers = sorted(number for number in counts if number > core_end)
        if missing or repeated or outliers:
            finding = {"target_type": "document", "target_id": doc_id,
                       "reason": "article_sequence_candidate_needs_review",
                       "observed_range": [min(numbers), core_end],
                       "missing_article_numbers": missing, "repeated_article_numbers": repeated,
                       "outlier_article_numbers": outliers}
            sequence_findings.append(finding)
            review.append(finding)
    page_hashes = defaultdict(list)
    for page in pages_clean:
        if page["text"].strip():
            page_hashes[hashlib.sha256(page["text"].encode("utf-8")).hexdigest()].append(page["page_id"])
    duplicate_groups = [ids for ids in page_hashes.values() if len(ids) > 1]
    for ids in duplicate_groups:
        review.append({"target_type": "page_group", "target_id": ids[0],
                       "reason": "exact_clean_text_duplicate_candidate", "page_ids": ids})
    write_jsonl(OUT / "manifests/files.jsonl", manifest)
    write_jsonl(OUT / "interim/pages_raw.jsonl", pages_raw)
    write_jsonl(OUT / "interim/pages_clean.jsonl", pages_clean)
    write_jsonl(OUT / "processed/documents.jsonl", documents)
    write_jsonl(OUT / "processed/units.jsonl", units)
    # No legal text is accepted without image/source and metadata review.
    write_jsonl(OUT / "processed/chunks_legal.jsonl", [])
    write_jsonl(OUT / "review/review_queue.jsonl", review)
    counts = Counter(p["quality_status"] for p in pages_clean)
    methods = Counter(p["extraction_method"] for p in pages_clean)
    ocr_errors = Counter(str(p["ocr_error"]) for p in pages_clean if p["ocr_error"])
    ocr_records = [json.loads(line)
                   for entry in manifest if entry["document_id"] in SCAN_IDS
                   for line in (OUT / "interim/ocr_cache" / f"{entry['file_id']}.jsonl").open(encoding="utf-8")]
    missing_ocr_engine = sum(not row.get("ocr_engine") for row in ocr_records)
    retroactive_hashes = sum(bool(row.get("hash_added_after_ocr")) for row in ocr_records)
    total_pdf = sum(e["page_count"] or 0 for e in manifest)
    report = f"""# Báo cáo làm sạch dữ liệu pháp luật

Thời điểm chạy (UTC): {datetime.now(timezone.utc).isoformat()}

- Nguồn: thư mục `Dataset Luật/`; không tìm thấy ZIP gốc, nên `archive_entry_name=null`.
- Tệp tài liệu: {len(manifest)} (PDF: {sum(e['page_count'] is not None for e in manifest)}, DOC: {sum(e['page_count'] is None for e in manifest)}).
- Trang PDF vật lý: {total_pdf}. Trang DOC giả để giữ nội dung: 1, không phải số trang gốc.
- Trang theo trạng thái: {dict(counts)}.
- Phương pháp đọc: {dict(methods)}.
- Lỗi hoặc thiếu OCR: {dict(ocr_errors)}. Trang liên quan giữ bản chữ PDF dự phòng và nằm trong hàng chờ kiểm tra.
- OCR provenance: {missing_ocr_engine} bản ghi thiếu metadata engine/revision; {retroactive_hashes} hash văn bản được tính sau OCR. Không suy đoán metadata còn thiếu.
- Mục cần xem lại: {len(review)}.
- Nhóm trang trùng nguyên văn sau chuẩn hóa an toàn: {len(duplicate_groups)}; chỉ đánh dấu kiểm tra, không tự xóa.
- Văn bản có chuỗi Điều ứng viên thiếu/lặp: {len(sequence_findings)}; chi tiết trong `data/review/review_queue.jsonl`, không tự sinh Điều thiếu.
- Chunk được nghiệm thu: 0. Project Owner xác nhận đã đối chiếu OCR với ảnh; chưa có quyết định từng trang, QA toàn văn, duyệt chunk và metadata, nên không xuất corpus embedding.
- DOC đã chuyển thêm sang `data/interim/converted/resolution_254_2025.docx` bằng `textutil` để lưu định dạng có cấu trúc; chưa đối chiếu trực quan với DOC gốc.

## Cần hoàn tất trước khi nghiệm thu

1. Ghi và xử lý các ngoại lệ sau xác nhận đối chiếu OCR của Project Owner; lấy mẫu QA có seed cố định ít nhất 10% trang OCR trên từng tệp, tăng cỡ mẫu nếu có lỗi hệ thống.
2. Kiểm tra thứ tự đọc, bảng, mẫu biểu, chân trang, điểm nối các phần và chuỗi điều. `units.jsonl` lưu trang, tiêu đề và ứng viên điều ghép qua trang; chưa chứng minh cấu trúc điều hoàn chỉnh.
3. Xác minh số hiệu, ngày ban hành, hiệu lực và quan hệ sửa đổi từ nội dung/nguồn chính thức. `document_number` chỉ là ứng viên regex từ ba trang đầu.
4. Duyệt từng chunk theo nguồn trước khi chuyển `quality_status` sang `accepted`.

Tệp `pages_raw.jsonl` giữ bản đọc thô. `pages_clean.jsonl` chỉ chuẩn hóa Unicode NFC, xuống dòng và khoảng trắng không ngắt, không tự sửa chữ pháp lý.

## Chạy lại

Trên macOS có Swift/Vision, `textutil` và Python `pdfplumber`:

```sh
python3 scripts/run_ocr.py
python3 scripts/clean_legal_data.py
python3 scripts/validate_legal_data.py
```
"""
    (OUT / "reports").mkdir(parents=True, exist_ok=True)
    temporary_report = OUT / "reports/cleaning_report.md.tmp"
    temporary_report.write_text(report, encoding="utf-8")
    temporary_report.replace(OUT / "reports/cleaning_report.md")
    print(f"PDF pages={total_pdf}; review items={len(review)}; accepted chunks=0")


if __name__ == "__main__":
    main()
