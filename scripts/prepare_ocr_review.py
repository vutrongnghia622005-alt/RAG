#!/usr/bin/env python3
"""Build a reproducible, source-linked manual review sample of scanned PDFs."""

import hashlib
import html
import io
import json
import math
import os
import random
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import pdfplumber


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = 20261022
SCAN_IDS = {"decree_50_2026", "decree_101_2024", "decree_96_2024",
            "decree_49_2026", "decree_226_2025", "decree_102_2024",
            "decree_102_2024_appendix", "civil_code_2015"}
SAMPLE = DATA / "review/ocr_review_sample.jsonl"
REPORT = DATA / "reports/ocr_review_plan.md"
SHEET = DATA / "review/ocr_review_sheet.html"
PREVIEWS = DATA / "review/ocr_preview"


def rows(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def sha256(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for piece in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(piece)
    return value.hexdigest()


def atomic_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def main():
    if SAMPLE.exists():
        for line_number, existing in enumerate(rows(SAMPLE), 1):
            if (existing.get("review_status") != "pending_manual_review"
                    or existing.get("review_decision") not in (None, "")):
                raise RuntimeError(
                    f"Refusing to overwrite reviewed OCR sample at line {line_number}: "
                    f"{existing.get('page_id')}. Preserve decisions before regenerating."
                )
    manifest = rows(DATA / "manifests/files.jsonl")
    scanned = [row for row in manifest if row["document_id"] in SCAN_IDS]
    if len(scanned) != 9 or sum(row["page_count"] for row in scanned) != 898:
        raise ValueError("Expected 9 scanned PDFs with 898 physical pages")
    pages = {(row["file_id"], row["page_number"]): row
             for row in rows(DATA / "interim/pages_clean.jsonl")}
    review = rows(DATA / "review/review_queue.jsonl")
    errors_in_queue = {(row.get("file_id"), row.get("page_number"))
                       for row in review if row.get("target_type") == "page"
                       and any(word in str(row.get("reason", "")).lower()
                               for word in ("error", "failed", "missing", "empty"))}
    sample, summaries = [], []
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    for file in scanned:
        file_id, count = file["file_id"], file["page_count"]
        source = (ROOT / file["raw_relative_path"]).resolve()
        if not source.is_relative_to(ROOT) or not source.is_file() or sha256(source) != file["sha256"]:
            raise ValueError(f"Source missing, outside workspace, or hash changed: {file_id}")
        cache_path = DATA / "interim/ocr_cache" / f"{file_id}.jsonl"
        cache = {row["page_number"]: row for row in rows(cache_path)} if cache_path.is_file() else {}
        reasons = {}
        for number in range(1, count + 1):
            page = pages.get((file_id, number))
            if not page or page["document_id"] != file["document_id"]:
                raise ValueError(f"Missing or mismatched clean page: {file_id} p{number}")
            risk = []
            if number == 1:
                risk.append("first_page")
            if number == count:
                risk.append("last_page")
            if page.get("ocr_error") or (file_id, number) in errors_in_queue or cache.get(number, {}).get("error"):
                risk.append("ocr_error")
            if number not in cache:
                risk.append("ocr_cache_missing")
            if not page.get("text", "").strip() or not cache.get(number, {}).get("text", "").strip():
                risk.append("empty_ocr_text")
            confidence = page.get("ocr_confidence")
            if isinstance(confidence, (int, float)) and confidence < 0.8:
                risk.append("ocr_confidence_below_0.80")
            reasons[number] = risk
        target = math.ceil(count / 10)
        state = int(hashlib.sha256(f"{SEED}:{file_id}".encode()).hexdigest(), 16)
        random_pages = set(random.Random(state).sample(range(1, count + 1), target))
        mandatory_pages = {number for number, risk in reasons.items() if risk}
        selected = sorted(random_pages | mandatory_pages)
        summaries.append((file, target, len(selected), len(mandatory_pages), len(cache)))
        with pdfplumber.open(source) as pdf:
            if len(pdf.pages) != count:
                raise ValueError(f"Physical PDF page count changed: {file_id}")
            for number in selected:
                page = pages[(file_id, number)]
                cached = cache.get(number, {})
                preview = PREVIEWS / f"{file_id}_p{number:04d}.jpg"
                image = pdf.pages[number - 1].to_image(resolution=110).original.convert("RGB")
                buffer = io.BytesIO()
                image.save(buffer, format="JPEG", quality=75, optimize=True)
                preview_bytes = buffer.getvalue()
                temporary = preview.with_suffix(".jpg.tmp")
                temporary.write_bytes(preview_bytes)
                temporary.replace(preview)
                sample.append({
                    "file_id": file_id, "document_id": file["document_id"],
                    "page_id": page["page_id"], "page_number": number,
                    "page_number_basis": "pdf_physical", "source_relative_path": file["raw_relative_path"],
                    "source_sha256": file["sha256"], "preview_relative_path": str(preview.relative_to(ROOT)),
                    "preview_sha256": hashlib.sha256(preview_bytes).hexdigest(),
                    "selection_reasons": sorted(set(reasons[number] + (["seeded_10_percent"] if number in random_pages else []))),
                    "risk_reasons": sorted(reason for reason in reasons[number] if reason not in {"first_page", "last_page"}),
                    "ocr_confidence": page.get("ocr_confidence"),
                    "ocr_error": page.get("ocr_error") or cached.get("error"),
                    "extraction_method": page["extraction_method"], "clean_character_count": len(page["text"]),
                    "ocr_text": page["text"],
                    "review_status": "pending_manual_review", "review_decision": None,
                })
        print(f"{file['original_filename']}: {len(selected)}/{count} pages (seeded={target}, mandatory={len(mandatory_pages)})", flush=True)

    atomic_text(SAMPLE, "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in sample))
    cards = []
    for row in sample:
        pdf_link = quote(os.path.relpath(ROOT / row["source_relative_path"], SHEET.parent), safe="/")
        image_link = quote(os.path.relpath(ROOT / row["preview_relative_path"], SHEET.parent), safe="/")
        confidence = row["ocr_confidence"]
        confidence_label = f"{confidence:.3f}" if isinstance(confidence, (int, float)) else "unknown"
        title = f"{row['source_relative_path']} — PDF page {row['page_number']}"
        cards.append(
            '<article><h2>' + html.escape(title) + '</h2>'
            '<p>File ID: <code>' + html.escape(row["file_id"]) + '</code> | OCR confidence: '
            + confidence_label + ' | Risks: ' + html.escape(", ".join(row["risk_reasons"]) or "none")
            + ' | <a href="' + html.escape(pdf_link + f"#page={row['page_number']}", quote=True)
            + '">Open source PDF</a></p>'
            + '<div class="pair"><img loading="lazy" src="' + html.escape(image_link, quote=True)
            + '" alt="Preview of ' + html.escape(title, quote=True) + '"><pre>'
            + html.escape(row["ocr_text"]) + '</pre></div></article>'
        )
    sheet = ("<!doctype html><html lang=\"vi\"><meta charset=\"utf-8\">"
             "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
             "<title>OCR manual review sheet</title><style>body{font:16px system-ui;max-width:1500px;"
             "margin:auto;padding:20px;color:#222}article{border-top:1px solid #bbb;padding:18px 0}"
             ".pair{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}"
             "img{width:100%;height:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:0;"
             "font:14px/1.5 ui-monospace,monospace;background:#f5f5f5;padding:12px}"
             "@media(max-width:800px){.pair{grid-template-columns:1fr}}</style>"
             "<h1>OCR manual review sample</h1><p>" + str(len(sample))
             + " pages. Pending manual review. Compare text with the source PDF at full resolution."
             " No decisions are recorded in this sheet.</p>" + "".join(cards) + "</html>\n")
    atomic_text(SHEET, sheet)
    counts = Counter(reason for row in sample for reason in row["selection_reasons"])
    table = "\n".join(
        f"| `{file['raw_relative_path']}` | {file['page_count']} | {target} | {mandatory} | {selected} | {cache} |"
        for file, target, selected, mandatory, cache in summaries)
    report = f"""# Kế hoạch đối chiếu OCR theo ảnh

Seed cố định: `{SEED}`. Tỷ lệ mẫu ngẫu nhiên: `ceil(10% × số trang)` cho từng tệp; cộng trang đầu, trang cuối và trang có lỗi/rủi ro OCR. Tạo lại bằng `python3 scripts/prepare_ocr_review.py`.

| PDF nguồn | Trang | Mẫu ngẫu nhiên | Trang bắt buộc | Tổng chọn | OCR cache |
|---|---:|---:|---:|---:|---:|
{table}

- Tổng PDF scan: {len(scanned)}; trang vật lý: {sum(file['page_count'] for file in scanned)}; trang chọn: {len(sample)}.
- Số trang theo lý do chọn: {dict(sorted(counts.items()))}.
- Mỗi dòng `data/review/ocr_review_sample.jsonl` có tệp nguồn, số trang PDF vật lý, preview, confidence và trạng thái `pending_manual_review`.
- `data/review/ocr_review_sheet.html` đặt ảnh preview cạnh OCR text và liên kết PDF gốc ở đúng trang; không có nút duyệt giả.
- Chạy lại sẽ dừng trước khi ghi tệp nếu sample đã có `review_decision` hoặc `review_status` khác `pending_manual_review`.
- Preview JPEG 110 DPI dùng để định vị trang. Khi duyệt chữ nhỏ, số, dấu và bảng, mở PDF gốc ở đúng trang và phóng lớn để đối chiếu.
- Preview được render lại từ PDF và ghi SHA-256 ở mỗi lần chạy, tránh dùng ảnh cache sai trang.
- Project Owner xác nhận đã so từng dòng OCR với ảnh trên 898 trang, gồm cả dấu nhận, chữ ký số và bảng phụ lục; xem `data/reports/ocr_owner_attestation_2026-10-24.md`. Tệp mẫu này vẫn chưa có quyết định từng trang.
- Không đổi `quality_status` hay đưa OCR vào `chunks_legal.jsonl` chỉ từ xác nhận cấp tập dữ liệu; cần xử lý ngoại lệ QA và duyệt chunk/metadata.

## Việc người duyệt cần làm

Đối chiếu từng trang được chọn với PDF gốc, đặc biệt từ phủ định, số điều/khoản, thời hạn, tỷ lệ, bảng và phần bị dấu đóng che. Ghi lỗi theo `file_id`/`page_number`; nếu có lỗi lặp theo mẫu, mở rộng kiểm tra toàn bộ nhóm trang liên quan. Kết quả mẫu 10% không chứng minh tất cả trang OCR đúng.
"""
    atomic_text(REPORT, report)
    print(f"Wrote {len(sample)} pending review rows and previews")


if __name__ == "__main__":
    main()
