#!/usr/bin/env python3
"""Build unverified article/clause candidates, split by logical legal document."""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = DATA / "interim/chunks_by_document"
ARTICLE = re.compile(r"^[ \t]*Điều[ \t]+(\d+[A-Za-z]?)[ \t]*[.．:]", re.I)
CLAUSE = re.compile(r"(?m)^([ \t]*)(\d{1,2})[.．][ \t]+")
STRUCTURAL = re.compile(r"(?mi)^[ \t]*(?:CHƯƠNG|MỤC|PHẦN)[ \t]+(?:[IVXLCDM]+|\d+)[ \t]*(?:\n|$)")
STRUCTURAL_LABEL = re.compile(r"(?i)^(?:CHƯƠNG|MỤC|TIỂU MỤC|PHẦN)[ \t]+(?:[IVXLCDM]+|\d+)$")
ARTICLE_VARIANT = re.compile(r"(?mi)^[ \t]*(?:Đi[ềê]u|Di[eềê]u)[ \t]+\d+[ \t]*[.．:]")
APPENDIX = re.compile(r"(?mi)^\s*Ph[uụ]\s+l[uụ]c\s*(?:\d+|[IVX]+)?\s*$")
GAZETTE_HEADER = re.compile(r"^CÔNG BÁO/Số[^\n]*\n")
AMENDMENT_SIGNATURE = re.compile(r"(?m)^CHỦ TỊCH QUỐC HỘI\nTrần Thanh Mẫn\s*$")


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def source_text(spans, pages):
    return "".join(pages[(span["file_id"], span["page_number"])]["text"]
                   [span["clean_char_start"]:span["clean_char_end"]] for span in spans)


def render_text(spans, pages):
    return "".join(span.get("joiner_before", "") + pages[(span["file_id"], span["page_number"])]["text"]
                   [span["clean_char_start"]:span["clean_char_end"]] for span in spans)


def markers(spans, pages, pattern):
    cursor = 0
    for span in spans:
        segment = pages[(span["file_id"], span["page_number"])]["text"]
        segment = segment[span["clean_char_start"]:span["clean_char_end"]]
        for match in pattern.finditer(segment):
            yield cursor + match.start(), match
        cursor += len(segment)


def slice_spans(spans, start, end):
    result = []
    cursor = 0
    for span in spans:
        length = span["clean_char_end"] - span["clean_char_start"]
        left, right = max(start, cursor), min(end, cursor + length)
        if left < right:
            result.append({**span, "clean_char_start": span["clean_char_start"] + left - cursor,
                           "clean_char_end": span["clean_char_start"] + right - cursor})
        cursor += length
    if end > cursor:
        raise ValueError("Chunk exceeds source spans")
    return result


def exclude_verified_margin(spans, doc_id, pages):
    """Remove two visually confirmed margins from Law 43 candidate spans only."""
    if doc_id != "amendment_law_43_2024":
        return spans, []
    result, removed = [], []
    for span in spans:
        page = pages[(span["file_id"], span["page_number"])]
        if page["page_number"] != 2:
            result.append(span)
            continue
        text = page["text"]
        exclusions = []
        for pattern, reason in ((GAZETTE_HEADER, "gazette_header"),
                                (AMENDMENT_SIGNATURE, "final_signature")):
            match = pattern.search(text)
            if match:
                exclusions.append((match.start(), match.end(), reason))
        cursor = span["clean_char_start"]
        for start, end, reason in sorted(exclusions):
            left, right = max(start, span["clean_char_start"]), min(end, span["clean_char_end"])
            if left >= right:
                continue
            if cursor < left:
                result.append({**span, "clean_char_start": cursor, "clean_char_end": left})
            removed.append({"file_id": span["file_id"], "page_number": 2,
                            "clean_char_start": left, "clean_char_end": right,
                            "reason": reason, "text": text[left:right]})
            cursor = right
        if cursor < span["clean_char_end"]:
            result.append({**span, "clean_char_start": cursor})
    return result, removed


def clause_starts(spans, pages):
    matches = list(markers(spans, pages, CLAUSE))
    if not matches:
        return [], None
    numbers = [int(match.group(2)) for _, match in matches]
    if numbers[0] != 1 or numbers != list(range(1, len(numbers) + 1)):
        return [], "ambiguous_clause_sequence"
    return [(offset, str(number)) for (offset, _), number in zip(matches, numbers)], None


def clear_structural_tail(tail):
    if len(tail) > 300 or ARTICLE_VARIANT.search(tail) or re.search(
            r"(?m)^[ \t]*\d{1,2}[.．][ \t]+", tail):
        return False
    for line in tail.splitlines():
        stripped = line.strip()
        if stripped and not STRUCTURAL_LABEL.fullmatch(stripped) and any(char.islower() for char in stripped):
            return False
    return True


def main():
    documents = read_jsonl(DATA / "processed/documents.jsonl")
    pages = {(row["file_id"], row["page_number"]): row
             for row in read_jsonl(DATA / "interim/pages_clean.jsonl")}
    appendix_start = {}
    for page in pages.values():
        if APPENDIX.search(page["text"]):
            key = (page["document_id"], page["file_id"])
            appendix_start[key] = min(appendix_start.get(key, page["page_number"]), page["page_number"])
    units = read_jsonl(DATA / "processed/units.jsonl")
    by_doc = defaultdict(list)
    findings = Counter()
    covered = defaultdict(list)
    excluded = []
    for unit in units:
        if unit["unit_type"] != "article_candidate":
            continue
        doc_id = unit["document_id"]
        spans = unit["source_spans"]
        first_file = spans[0]["file_id"]
        if any(span["file_id"] != first_file for span in spans):
            spans = [span for span in spans if span["file_id"] == first_file]
            findings["article_cut_at_part_boundary"] += 1
        spans, removed = exclude_verified_margin(spans, doc_id, pages)
        excluded.extend(removed)
        findings.update(item["reason"] for item in removed)
        text = source_text(spans, pages)
        structure_reason = None
        for offset, _ in markers(spans, pages, STRUCTURAL):
            if offset <= text.find("\n") or text[:offset].count("“") > text[:offset].count("”"):
                continue
            tail = text[offset:]
            if not clear_structural_tail(tail):
                structure_reason = "possible_unparsed_article_after_heading"
                findings[structure_reason] += 1
                break
            spans = slice_spans(spans, 0, offset)
            text = text[:offset]
            findings["trailing_structural_heading_excluded"] += 1
            break
        for span in spans:
            covered[(span["file_id"], span["page_number"])].append(
                (span["clean_char_start"], span["clean_char_end"]))
        if not ARTICLE.match(text) or ARTICLE.match(text).group(1) != unit["article_number"]:
            findings["article_heading_mismatch"] += 1
        starts, reason = clause_starts(spans, pages)
        if reason:
            findings[reason] += 1
        if structure_reason:
            starts = []
            reason = structure_reason
        # Numbered fields in the decree appendix are form content, not legal clauses.
        first_span = spans[0]
        in_appendix = first_span["page_number"] >= appendix_start.get(
            (doc_id, first_span["file_id"]), float("inf"))
        if doc_id == "decree_102_2024_appendix" or in_appendix or re.search(
                r"(?mi)^\s*(?:PHỤ LỤC|MẪU SỐ)\b", text):
            starts = []
            findings["appendix_or_form_structure"] += 1
            if not structure_reason:
                reason = "appendix_or_form_structure"
        boundaries = [(0, None)] + starts if starts and starts[0][0] > 0 else starts
        if not boundaries:
            boundaries = [(0, None)]
        for index, (start, clause) in enumerate(boundaries):
            end = boundaries[index + 1][0] if index + 1 < len(boundaries) else len(text)
            if end == start:
                continue
            chunk_spans = slice_spans(spans, start, end)
            assert source_text(chunk_spans, pages) == text[start:end]
            for span_index, chunk_span in enumerate(chunk_spans):
                if span_index and (chunk_span["file_id"], chunk_span["page_number"]) != (
                        chunk_spans[span_index - 1]["file_id"], chunk_spans[span_index - 1]["page_number"]):
                    chunk_span["joiner_before"] = "\n"
            chunk_text = render_text(chunk_spans, pages)
            chunk = {
                "chunk_id": f"{unit['unit_id']}__{'clause_' + clause if clause else 'intro' if starts else 'article'}",
                "document_id": doc_id,
                "version_id": "source_original_unverified",
                "source_unit_id": unit["unit_id"],
                "chunk_type": "clause_candidate" if clause else ("article_intro" if starts else "article_candidate"),
                "article_number": unit["article_number"],
                "article_title": unit.get("article_title"),
                "clause": clause,
                "point": None,
                "text": chunk_text,
                "source_spans": chunk_spans,
                "verification_status": "unverified",
                "quality_status": "needs_review",
                "review_reason": reason,
            }
            if index == 0 and removed:
                chunk["excluded_source_spans"] = removed
            by_doc[doc_id].append(chunk)
        assert "".join(source_text(chunk["source_spans"], pages)
                       for chunk in by_doc[doc_id][-len(boundaries):]) == text

    OUTPUT.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    long_chunks = 0
    for document in documents:
        doc_id = document["document_id"]
        chunks = by_doc[doc_id]
        for chunk in chunks:
            chunk.update({"document_number": document.get("document_number"),
                          "document_type": document.get("document_type"),
                          "title": document.get("title"),
                          "effective_from": document.get("effective_from"),
                          "effective_to": document.get("effective_to"),
                          "appendix_of": document.get("appendix_of")})
            for span in chunk["source_spans"]:
                span["page_number_basis"] = pages[(span["file_id"], span["page_number"])]["page_number_basis"]
            assert render_text(chunk["source_spans"], pages) == chunk["text"]
            counts[chunk["chunk_type"]] += 1
            long_chunks += len(chunk["text"]) > 8000
        path = OUTPUT / f"{doc_id}.jsonl"
        with path.open("w", encoding="utf-8") as stream:
            for chunk in chunks:
                stream.write(json.dumps(chunk, ensure_ascii=False, sort_keys=True) + "\n")
    if len(list(OUTPUT.glob("*.jsonl"))) != len(documents):
        raise ValueError("Output file count differs from document count")
    uncovered = 0
    for key, page in pages.items():
        mask = bytearray(len(page["text"]))
        for start, end in covered[key]:
            mask[start:end] = b"\x01" * (end - start)
        uncovered += sum(not mask[i] and not char.isspace() for i, char in enumerate(page["text"]))
    report = ("# Ứng viên chunk theo điều và khoản\n\n"
              f"- Văn bản logic: {len(documents)}; tệp JSONL: {len(documents)}.\n"
              f"- Chunk: {sum(counts.values())}; theo loại: {dict(counts)}.\n"
              f"- Trường hợp cần rà cấu trúc: {dict(findings)}.\n"
              f"- Chunk dài hơn 8.000 ký tự: {long_chunks}; không cắt giữa quy định khi chưa rõ cấu trúc.\n"
              f"- Ký tự không trắng ngoài các Điều nhận diện được: {uncovered}; chưa xuất thành chunk.\n"
              f"- Vùng lề loại khỏi chunk (vẫn ở pages_clean): {len(excluded)}; nguồn/offset/nội dung:\n"
              + "".join(f"  - `{item['file_id']}` trang {item['page_number']} "
                        f"[{item['clean_char_start']}, {item['clean_char_end']}): "
                        f"{item['reason']} — `{item['text'].strip()}`\n" for item in excluded)
              +
              "- Chữ gốc lấy từ `pages_clean.jsonl`; `joiner_before` ghi dấu xuống dòng thêm ở ranh giới trang để tránh dính từ.\n"
              "- Phần trước khoản 1 nằm trong `article_intro`; điều không có khoản là `article_candidate`.\n"
              "- Phụ lục/mẫu biểu và chuỗi khoản không rõ giữ nguyên một điều, chờ rà thủ công.\n"
              "- Điều ở cuối mỗi phần PDF dừng tại tệp đó; phần mở đầu của tệp kế tiếp không ghép vào khoản.\n"
              "- Chỉ loại tiêu đề Chương/Mục/Phần có phần đuôi ngắn, rõ ràng; đuôi dài hoặc giống Điều/khoản OCR được giữ nguyên để rà.\n"
              "- Một số chunk nhiều trang vẫn chứa số trang, header hoặc footer OCR từ `pages_clean.jsonl`; cần rà ảnh trước RAG.\n"
              "- `data/processed/chunks_legal.jsonl` vẫn là cổng chỉ nhận chunk đã nghiệm thu.\n\n"
              "Chạy lại: `python3 scripts/chunk_legal_data.py`.\n")
    (DATA / "reports/chunking_report.md").write_text(report, encoding="utf-8")
    print(f"Wrote {sum(counts.values())} candidate chunks to {len(documents)} files")


if __name__ == "__main__":
    main()
