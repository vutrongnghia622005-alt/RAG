#!/usr/bin/env python3
"""Apply or reverse image-reviewed OCR replacements into a new cache file."""

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/review/ocr_corrections.jsonl"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve() or args.output.exists():
        parser.error("output must be a new path distinct from input")

    all_corrections = [json.loads(line) for line in MANIFEST.open(encoding="utf-8") if line.strip()]
    if not all_corrections or len({item["correction_id"] for item in all_corrections}) != len(all_corrections):
        raise ValueError("Correction manifest is empty or has duplicate IDs")
    file_id = args.input.stem
    corrections = [item for item in all_corrections if item["file_id"] == file_id]
    if not corrections or len({item["page_number"] for item in corrections}) != len(corrections):
        raise ValueError(f"Expected one correction per page for {file_id}")
    for item in corrections:
        source = ROOT / item["raw_relative_path"]
        if digest(source.read_bytes()) != item["source_file_sha256"]:
            raise ValueError(f"Source PDF hash changed: {source}")

    rows = [json.loads(line) for line in args.input.open(encoding="utf-8") if line.strip()]
    for item in corrections:
        matches = [row for row in rows if row["page_number"] == item["page_number"]]
        if len(matches) != 1:
            raise ValueError(f"Expected one OCR row for page {item['page_number']}")
        row = matches[0]
        current_hash = digest(row["text"].encode("utf-8"))
        if row.get("text_sha256") != current_hash or current_hash not in {
                item["ocr_page_text_sha256_before"], item["ocr_page_text_sha256_after"]}:
            raise ValueError(f"OCR page content/hash changed: {item['correction_id']}")
        old, new = (item["after"], item["before"]) if args.reverse else (item["before"], item["after"])
        if row["text"].count(old) == 1 and row["text"].count(new) == 0:
            row["text"] = row["text"].replace(old, new, 1)
        elif row["text"].count(new) != 1 or row["text"].count(old) != 0:
            raise ValueError(f"Correction does not match uniquely: {item['correction_id']}")
        row["text_sha256"] = digest(row["text"].encode("utf-8"))
        applied = set(row.get("correction_ids_applied", []))
        applied.discard(item["correction_id"]) if args.reverse else applied.add(item["correction_id"])
        if applied:
            row["correction_ids_applied"] = sorted(applied)
        else:
            row.pop("correction_ids_applied", None)

    for item in corrections:
        expected = item["ocr_page_text_sha256_before" if args.reverse else "ocr_page_text_sha256_after"]
        target = next(row for row in rows if row["page_number"] == item["page_number"])
        if target["text_sha256"] != expected:
            raise ValueError(f"Corrected page hash differs from manifest: {item['correction_id']}")
    with args.output.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
