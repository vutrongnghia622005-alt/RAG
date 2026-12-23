#!/usr/bin/env python3
"""OCR the nine scanned PDFs listed in the project cleaning guide."""

import json
import hashlib
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCAN_IDS = {
    "decree_50_2026", "decree_101_2024", "decree_96_2024",
    "decree_49_2026", "decree_226_2025", "decree_102_2024",
    "decree_102_2024_appendix", "civil_code_2015",
}


def run(entry):
    source = ROOT / entry["raw_relative_path"]
    target = ROOT / "data/interim/ocr_cache" / f"{entry['file_id']}.jsonl"
    target.parent.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment["SWIFT_MODULE_CACHE_PATH"] = "/private/tmp/swift-module-cache"
    environment["CLANG_MODULE_CACHE_PATH"] = "/private/tmp/clang-module-cache"
    result = subprocess.run(
        ["swift", str(ROOT / "scripts/ocr_pages.swift"), str(source), str(target)],
        env=environment, text=True, capture_output=True,
    )
    rows = [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines()] if target.exists() else []
    changed = False
    for row in rows:
        if row.get("text") and not row.get("text_sha256"):
            row["text_sha256"] = hashlib.sha256(row["text"].encode("utf-8")).hexdigest()
            row["hash_added_after_ocr"] = True
            changed = True
    if changed:
        temporary = target.with_suffix(".tmp")
        temporary.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")
        temporary.replace(target)
    latest = {row["page_number"]: row for row in rows}
    errors = sum(bool(row.get("error")) for row in latest.values())
    return source.name, len(latest), entry["page_count"], errors, result.returncode, result.stderr[-400:]


def main():
    manifest = [json.loads(line) for line in (ROOT / "data/manifests/files.jsonl").read_text(encoding="utf-8").splitlines()]
    requested = set(sys.argv[1:]) or SCAN_IDS
    if not requested <= SCAN_IDS:
        raise SystemExit(f"Unknown scan document IDs: {requested - SCAN_IDS}")
    selected = [entry for entry in manifest if entry["document_id"] in requested]
    if not sys.argv[1:]:
        assert len(selected) == 9, f"Expected nine scanned PDFs, found {len(selected)}"
        assert sum(entry["page_count"] for entry in selected) == 898
    failed = False
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run, entry) for entry in selected]
        for future in as_completed(futures):
            name, done, total, errors, code, stderr = future.result()
            print(f"{name}: {done}/{total} pages; OCR errors={errors}; exit={code}", flush=True)
            if code or errors or done != total:
                failed = True
                print(stderr, flush=True)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
