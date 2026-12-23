#!/usr/bin/env python3
"""Check source integrity and page/segment provenance of staged legal data."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from clean_legal_data import OUT, ROOT, SCAN_IDS, clean


def rows(name):
    with (OUT / name).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def main():
    files = rows("manifests/files.jsonl")
    documents = rows("processed/documents.jsonl")
    raw = rows("interim/pages_raw.jsonl")
    cleaned = rows("interim/pages_clean.jsonl")
    units = rows("processed/units.jsonl")
    chunks = rows("processed/chunks_legal.jsonl")
    review = rows("review/review_queue.jsonl")
    assert len(files) == 17
    assert len({f["file_id"] for f in files}) == len(files)
    assert len({d["document_id"] for d in documents}) == len(documents)
    assert {file_id for d in documents for file_id in d["file_ids"]} == {f["file_id"] for f in files}
    for entry in files:
        path = ROOT / entry["raw_relative_path"]
        assert path.is_file(), path
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
        if entry["document_id"] in SCAN_IDS:
            cache = rows(f"interim/ocr_cache/{entry['file_id']}.jsonl")
            latest = {row["page_number"]: row for row in cache}
            assert set(latest) == set(range(1, entry["page_count"] + 1)), entry["file_id"]
            for record in latest.values():
                assert record.get("text", "").strip() and not record.get("error"), entry["file_id"]
                if record.get("text_sha256"):
                    assert hashlib.sha256(record["text"].encode()).hexdigest() == record["text_sha256"]
    assert sum(f["page_count"] or 0 for f in files) == 1379
    assert len(raw) == len(cleaned) == 1380
    assert len({p["page_id"] for p in cleaned}) == len(cleaned)
    by_raw = {p["page_id"]: p for p in raw}
    by_clean = {p["page_id"]: p for p in cleaned}
    by_file = Counter(p["file_id"] for p in cleaned)
    for entry in files:
        assert by_file[entry["file_id"]] == (entry["page_count"] or 1)
    for page in cleaned:
        source = by_raw[page["page_id"]]
        assert page["text"] == clean(source["text"]), page["page_id"]
        assert source["file_id"] == page["file_id"]
        assert page["raw_page_id"] == page["page_id"]
        if page["ocr_error"]:
            assert page["quality_status"] == "needs_review"
            assert page["extraction_method"] == "vision_ocr_failed_pdf_fallback"
        for block in source["blocks"]:
            assert len(block["bbox"]) == 4
            assert block["bbox"][0] <= block["bbox"][2]
            assert block["bbox"][1] <= block["bbox"][3]
    assert len({u["unit_id"] for u in units}) == len(units)
    for unit in units:
        pieces = []
        for span in unit["source_spans"]:
            page_id = f"{span['file_id']}_p{span['page_number']:04d}"
            page = by_clean[page_id]
            begin, end = span["clean_char_start"], span["clean_char_end"]
            assert 0 <= begin <= end <= len(page["text"]), unit["unit_id"]
            pieces.append(page["text"][begin:end])
        if unit["unit_type"] == "article_candidate":
            assert unit["text"] == "\n".join(pieces), unit["unit_id"]
        elif unit["unit_type"] == "page":
            assert unit["text"] == pieces[0], unit["unit_id"]
    queued = {r["target_id"] for r in review if r["target_type"] == "page"}
    assert all(p["page_id"] in queued for p in cleaned if p["quality_status"] == "needs_review")
    assert all(c["quality_status"] == "accepted" for c in chunks)
    print(f"PASS: {len(files)} files, 1379 PDF pages, {len(units)} units, {len(review)} review items, {len(chunks)} accepted chunks")


if __name__ == "__main__":
    main()
