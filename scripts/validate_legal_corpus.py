#!/usr/bin/env python3
"""CV01: validate accepted legal chunks before any embedding index is built."""

import hashlib
import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CORPUS = DATA / "processed/chunks_legal.jsonl"
DOCUMENTS = DATA / "processed/documents.jsonl"
FILES = DATA / "manifests/files.jsonl"
PAGES = DATA / "interim/pages_clean.jsonl"
CLEANING_REPORT = DATA / "reports/cleaning_report.md"
REPORT = DATA / "reports/input_validation.md"
MANIFEST = DATA / "manifests/corpus_manifest.json"
REJECTED = DATA / "review/rejected_chunks.jsonl"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def load_jsonl(path):
    rows, errors, lines = [], [], 0
    if not path.is_file():
        return rows, [{"line_number": None, "reason": "missing_file"}], lines
    with path.open(encoding="utf-8") as stream:
        for lines, line in enumerate(stream, 1):
            if not line.strip():
                errors.append({"line_number": lines, "reason": "blank_line"})
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                errors.append({"line_number": lines, "reason": f"invalid_json: {error.msg}"})
                continue
            if not isinstance(value, dict):
                errors.append({"line_number": lines, "reason": "json_value_not_object"})
                continue
            rows.append((lines, value))
    return rows, errors, lines


def atomic_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def display_path(path):
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def main():
    source_rows = {}
    read_errors = {}
    line_counts = {}
    for name, path in {"corpus": CORPUS, "documents": DOCUMENTS,
                       "files": FILES, "pages": PAGES}.items():
        source_rows[name], read_errors[name], line_counts[name] = load_jsonl(path)
    blockers = []
    for name in ("documents", "files", "pages"):
        blockers.extend(f"{name}:{error['line_number']} {error['reason']}" for error in read_errors[name])
    if not CLEANING_REPORT.is_file() or "Trang PDF vật lý" not in CLEANING_REPORT.read_text(encoding="utf-8"):
        blockers.append("cleaning_report.md missing or lacks page coverage statistics")
    documents, files, pages = {}, {}, {}
    for _, row in source_rows["documents"]:
        key = row.get("document_id")
        if not isinstance(key, str) or not key or key in documents:
            blockers.append(f"documents: missing/duplicate document_id {key!r}")
        else:
            documents[key] = row
            if not isinstance(row.get("version_id"), str) or not row["version_id"].strip():
                blockers.append(f"documents: {key} invalid version_id")
    for _, row in source_rows["files"]:
        key = row.get("file_id")
        if not isinstance(key, str) or not key or key in files:
            blockers.append(f"files: missing/duplicate file_id {key!r}")
        else:
            files[key] = row
    for _, row in source_rows["pages"]:
        key = (row.get("file_id"), row.get("page_number"))
        if (not isinstance(key[0], str) or not isinstance(key[1], int)
                or key[0] not in files or key in pages):
            blockers.append(f"pages: missing/duplicate/unknown source {key!r}")
        else:
            pages[key] = row
    for file_id, row in files.items():
        path_text = row.get("raw_relative_path")
        if not isinstance(path_text, str) or not path_text:
            blockers.append(f"files: {file_id} missing raw_relative_path")
            continue
        path = (ROOT / path_text).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            blockers.append(f"files: {file_id} raw file missing/outside workspace")
        elif sha256(path) != row.get("sha256"):
            blockers.append(f"files: {file_id} raw SHA-256 mismatch")
        if row.get("document_id") not in documents:
            blockers.append(f"files: {file_id} unknown document_id")

    rejected, valid, seen_ids = [], [], set()
    for error in read_errors["corpus"]:
        rejected.append({"input_path": display_path(CORPUS),
                         "line_number": error["line_number"], "chunk_id": None,
                         "document_id": None, "source_spans": None,
                         "reasons": [error["reason"]]})
    for line_number, chunk in source_rows["corpus"]:
        reasons = []
        cid, doc_id = chunk.get("chunk_id"), chunk.get("document_id")
        if chunk.get("quality_status") != "accepted":
            rejected.append({"input_path": display_path(CORPUS), "line_number": line_number,
                             "chunk_id": cid, "document_id": doc_id,
                             "source_spans": chunk.get("source_spans"),
                             "reasons": [f"not_accepted:{chunk.get('quality_status')}"]})
            continue
        for field in ("chunk_id", "document_id", "version_id", "text", "quality_status", "source_spans"):
            if field not in chunk:
                reasons.append(f"missing_{field}")
        if not isinstance(cid, str) or not cid.strip():
            reasons.append("invalid_chunk_id")
        elif cid in seen_ids:
            reasons.append("duplicate_chunk_id")
        else:
            seen_ids.add(cid)
        if not isinstance(doc_id, str) or doc_id not in documents:
            reasons.append("unknown_document_id")
        if not isinstance(chunk.get("version_id"), str) or not chunk["version_id"].strip():
            reasons.append("invalid_version_id")
        elif isinstance(doc_id, str) and doc_id in documents and chunk["version_id"] != documents[doc_id].get("version_id"):
            reasons.append("version_id_mismatch")
        text = chunk.get("text")
        if not isinstance(text, str) or not text.strip():
            reasons.append("empty_or_invalid_text")
        elif "\ufffd" in text or "\x00" in text:
            reasons.append("replacement_or_null_character")
        elif re.fullmatch(r"\s*\d+\s*", text):
            reasons.append("only_page_number")
        elif len(text.strip()) < 250 and re.search(r"ký\s+số|ký\s+bởi|digital signature", text, re.I):
            reasons.append("signature_only_or_short_signature_text")
        if chunk.get("review_reason"):
            reasons.append("unresolved_review_reason")
        spans = chunk.get("source_spans")
        source_parts, methods = [], set()
        if not isinstance(spans, list) or not spans:
            reasons.append("missing_or_invalid_source_spans")
        else:
            for index, span in enumerate(spans):
                if not isinstance(span, dict):
                    reasons.append(f"span_{index}:not_object")
                    continue
                file_id, page_number = span.get("file_id"), span.get("page_number")
                file_row = files.get(file_id) if isinstance(file_id, str) else None
                page = pages.get((file_id, page_number)) if isinstance(file_id, str) and isinstance(page_number, int) else None
                if not file_row or file_row.get("document_id") != doc_id:
                    reasons.append(f"span_{index}:wrong_or_missing_file")
                if not isinstance(page_number, int) or page_number < 1 or (
                        file_row and file_row.get("page_count") is not None
                        and page_number > file_row["page_count"]):
                    reasons.append(f"span_{index}:invalid_page_number")
                if not page or page.get("document_id") != doc_id:
                    reasons.append(f"span_{index}:missing_or_wrong_page")
                    continue
                start, end = span.get("clean_char_start"), span.get("clean_char_end")
                if (not isinstance(start, int) or not isinstance(end, int)
                        or not 0 <= start < end <= len(page.get("text", ""))):
                    reasons.append(f"span_{index}:invalid_clean_offset")
                    continue
                joiner = span.get("joiner_before", "")
                if not isinstance(joiner, str):
                    reasons.append(f"span_{index}:invalid_joiner")
                    continue
                previous = spans[index - 1] if index else None
                expected = "\n" if previous and (previous.get("file_id"), previous.get("page_number")) != (file_id, page_number) else ""
                if joiner != expected:
                    reasons.append(f"span_{index}:wrong_page_joiner")
                source_parts.append(joiner + page["text"][start:end])
                methods.add(page.get("extraction_method"))
                if page.get("ocr_error"):
                    reasons.append(f"span_{index}:source_page_ocr_error")
                if span.get("page_number_basis", page.get("page_number_basis")) != page.get("page_number_basis"):
                    reasons.append(f"span_{index}:page_basis_mismatch")
            if isinstance(text, str) and len(source_parts) == len(spans) and "".join(source_parts) != text:
                reasons.append("source_text_mismatch")
        if reasons:
            rejected.append({"input_path": display_path(CORPUS), "line_number": line_number,
                             "chunk_id": cid, "document_id": doc_id,
                             "source_spans": spans, "reasons": sorted(set(reasons))})
        else:
            valid.append((chunk, methods))

    candidate_count, candidate_errors = 0, 0
    for path in sorted((DATA / "interim/chunks_by_document").glob("*.jsonl")):
        rows, errors, _ = load_jsonl(path)
        candidate_count += len(rows)
        candidate_errors += len(errors)
    if candidate_errors:
        blockers.append(f"interim candidates: {candidate_errors} invalid JSONL lines")
    if rejected:
        blockers.append(f"corpus input: {len(rejected)} lines rejected; builder requires accepted-only input")
    if not valid:
        blockers.append("Chưa có chunk accepted với nguồn hợp lệ để lập chỉ mục")
    indexable = not blockers and bool(valid)
    # Preserve the exact accepted input order: the builder consumes this JSONL in line order.
    ordered = valid
    canonical = "".join(json.dumps(chunk, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
                        for chunk, _ in ordered).encode("utf-8")
    corpus_hash = hashlib.sha256(canonical).hexdigest()
    counts_document = Counter(chunk["document_id"] for chunk, _ in valid)
    counts_version = Counter(chunk["version_id"] for chunk, _ in valid)
    counts_type = Counter(chunk.get("chunk_type") or chunk.get("unit_type") or "unknown" for chunk, _ in valid)
    counts_method = Counter(method for _, methods in valid for method in methods)
    rejection_reasons = Counter(reason for row in rejected for reason in row["reasons"])
    index_entries = ([{"vector_index": i, "chunk_id": chunk["chunk_id"],
                       "document_id": chunk["document_id"], "version_id": chunk["version_id"]}
                      for i, (chunk, _) in enumerate(ordered)] if indexable else [])
    manifest = {
        "status": "READY_FOR_CV02" if indexable else "BLOCKED", "indexable": indexable,
        "corpus_version": "legal_" + corpus_hash[:16] if indexable else None,
        "corpus_sha256": corpus_hash if indexable else None,
        "corpus_input_sha256": sha256(CORPUS) if CORPUS.exists() else None,
        "documents_sha256": sha256(DOCUMENTS) if DOCUMENTS.exists() else None,
        "files_manifest_sha256": sha256(FILES) if FILES.exists() else None,
        "pages_clean_sha256": sha256(PAGES) if PAGES.exists() else None,
        "cleaning_report_sha256": sha256(CLEANING_REPORT) if CLEANING_REPORT.exists() else None,
        "ordering": "accepted chunks in chunks_legal.jsonl line order; no sorting",
        "accepted_chunk_count": len(valid), "rejected_input_count": len(rejected),
        "rejection_reasons": dict(sorted(rejection_reasons.items())),
        "interim_candidate_count": candidate_count,
        "index_entries": index_entries, "blockers": blockers,
    }
    atomic_text(MANIFEST, json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    atomic_text(REJECTED, "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
                                   for row in rejected))
    report = f"""# CV01 — Kiểm tra đầu vào embedding

Trạng thái: **{'READY_FOR_CV02' if indexable else 'BLOCKED'}**. Indexable: `{str(indexable).lower()}`.

- `chunks_legal.jsonl`: {line_counts['corpus']} dòng; JSON hợp lệ: {len(source_rows['corpus'])}; lỗi JSON/dòng trống: {len(read_errors['corpus'])}.
- Metadata: {len(documents)} văn bản logic; {len(files)} tệp gốc; {len(pages)} bản ghi trang.
- Chunk accepted và nguồn hợp lệ: {len(valid)}. Dòng bị loại khỏi đầu vào chỉ mục: {len(rejected)}.
- Lý do loại: {dict(sorted(rejection_reasons.items()))}.
- Ứng viên ở `data/interim/chunks_by_document/`: {candidate_count}; bản ứng viên được giữ nguyên để đối chiếu với corpus accepted.
- Theo văn bản: {dict(sorted(counts_document.items()))}.
- Theo phiên bản: {dict(sorted(counts_version.items()))}.
- Theo loại chunk: {dict(sorted(counts_type.items()))}.
- Theo cách trích xuất trang nguồn: {dict(sorted(counts_method.items()))}.
- SHA-256 tệp corpus đầu vào: `{manifest['corpus_input_sha256']}`.
- SHA-256 metadata văn bản: `{manifest['documents_sha256']}`.
- SHA-256 corpus chuẩn hóa để đóng băng: `{manifest['corpus_sha256'] or 'not frozen'}`.
- Corpus version: `{manifest['corpus_version'] or 'not frozen'}`. Vector index được gán: {len(index_entries)}.
- Thứ tự vector: đúng thứ tự dòng `accepted` trong `chunks_legal.jsonl`, không sắp xếp lại; builder phải kiểm SHA-256 tệp đầu vào trước khi đọc.
- Lệnh `python3 scripts/validate_legal_corpus.py` trả mã 2 khi `BLOCKED`, mã 0 khi có thể chuyển CV02.

## Điều kiện chặn

""" + ("\n".join(f"- {item}" for item in blockers) if blockers else "- Không có.") + "\n\nChỉ các chunk `accepted` vượt kiểm schema, quan hệ văn bản và nguồn mới được xét lập chỉ mục. Kiểm tra này không thay thế đối chiếu nội dung với ảnh gốc. Không tạo vector trong CV01.\n"
    atomic_text(REPORT, report)
    print(f"CV01 {'READY_FOR_CV02' if indexable else 'BLOCKED'}: accepted_valid={len(valid)}, rejected={len(rejected)}, interim_candidates={candidate_count}, index_entries={len(index_entries)}")
    return 0 if indexable else 2


if __name__ == "__main__":
    raise SystemExit(main())
