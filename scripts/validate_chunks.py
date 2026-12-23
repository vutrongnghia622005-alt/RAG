#!/usr/bin/env python3
"""Read-only structural and provenance checks for unverified legal chunks."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "data"
CHUNKS = DATA / "interim/chunks_by_document"
ARTICLE = re.compile(r"^[ \t]*Điều[ \t]+(\d+[A-Za-z]?)[ \t]*[.．:]", re.I)
CLAUSE = re.compile(r"^\s*(\d{1,2})[.．]\s+", re.I)
KINDS = {"article_candidate", "article_intro", "clause_candidate"}


def read(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def check():
    doc_rows = read(DATA / "processed/documents.jsonl")
    file_rows = read(DATA / "manifests/files.jsonl")
    page_rows = read(DATA / "interim/pages_clean.jsonl")
    unit_rows = [x for x in read(DATA / "processed/units.jsonl")
                 if x["unit_type"] == "article_candidate"]
    docs = {x["document_id"]: x for x in doc_rows}
    files = {x["file_id"]: x for x in file_rows}
    pages = {(x["file_id"], x["page_number"]): x for x in page_rows}
    units = {x["unit_id"]: x for x in unit_rows}
    paths = sorted(CHUNKS.glob("*.jsonl"))
    errors, warnings = [], Counter()
    if len(docs) != len(doc_rows) or len(files) != len(file_rows) or len(pages) != len(page_rows) or len(units) != len(unit_rows):
        errors.append("duplicate document/file/page/article-unit ID in source data")
    if {p.stem for p in paths} != set(docs):
        errors.append("candidate files differ from document IDs")
    chunks, ids = [], set()
    by_unit = defaultdict(list)
    covered = defaultdict(list)
    for path in paths:
        for chunk in read(path):
            cid = chunk.get("chunk_id")
            if cid in ids:
                errors.append(f"duplicate chunk_id: {cid}")
            ids.add(cid)
            chunks.append(chunk)
            if chunk.get("quality_status") != "needs_review" or chunk.get("verification_status") != "unverified":
                errors.append(f"{cid}: candidate review/verification status is invalid")
            doc_id = chunk.get("document_id")
            if doc_id != path.stem or doc_id not in docs:
                errors.append(f"{cid}: wrong document/file mapping")
            unit = units.get(chunk.get("source_unit_id"))
            if not unit or unit["document_id"] != doc_id:
                errors.append(f"{cid}: invalid source_unit_id")
                continue
            by_unit[unit["unit_id"]].append(chunk)
            kind = chunk.get("chunk_type")
            if kind not in KINDS or chunk.get("article_number") != unit["article_number"]:
                errors.append(f"{cid}: invalid type/article label")
            if chunk.get("article_title") != unit.get("article_title"):
                errors.append(f"{cid}: article title differs from source unit")
            if kind == "clause_candidate":
                match = CLAUSE.match(chunk.get("text", ""))
                if not match or chunk.get("clause") != match.group(1):
                    errors.append(f"{cid}: clause label differs from text")
            elif chunk.get("clause") is not None:
                errors.append(f"{cid}: non-clause has clause label")
            if kind in {"article_candidate", "article_intro"}:
                match = ARTICLE.match(chunk.get("text", ""))
                if not match or match.group(1) != chunk["article_number"]:
                    errors.append(f"{cid}: article heading differs from label")
            if chunk.get("point") is not None:
                errors.append(f"{cid}: unexpected point label")
            if chunk.get("review_reason"):
                warnings["review_reason"] += 1
            if len(chunk.get("text", "")) > 8000:
                warnings["long_over_8000_chars"] += 1
            spans = chunk.get("source_spans") or []
            if not spans:
                errors.append(f"{cid}: missing source spans")
                continue
            parts, file_ids, uses_ocr = [], set(), False
            for index, span in enumerate(spans):
                file_id, page_number = span["file_id"], span["page_number"]
                file_ids.add(file_id)
                page = pages.get((file_id, page_number))
                if not page or file_id not in files or files[file_id]["document_id"] != doc_id:
                    errors.append(f"{cid}: source page/file belongs to another document")
                    continue
                if page["document_id"] != doc_id or span.get("page_number_basis") != page["page_number_basis"]:
                    errors.append(f"{cid}: page metadata mismatch")
                start, end = span["clean_char_start"], span["clean_char_end"]
                if not 0 <= start < end <= len(page["text"]):
                    errors.append(f"{cid}: invalid source offset")
                    continue
                joiner = span.get("joiner_before", "")
                previous_page = (spans[index - 1]["file_id"], spans[index - 1]["page_number"]) if index else None
                expected_joiner = "\n" if previous_page and previous_page != (file_id, page_number) else ""
                if joiner != expected_joiner:
                    errors.append(f"{cid}: invalid joiner_before")
                parts.append(joiner + page["text"][start:end])
                covered[(file_id, page_number)].append((start, end, cid))
                if page["extraction_method"] == "vision_ocr":
                    uses_ocr = True
            if uses_ocr:
                warnings["chunks_using_ocr"] += 1
            if len(file_ids) != 1:
                errors.append(f"{cid}: crosses physical files")
            if "".join(parts) != chunk.get("text"):
                errors.append(f"{cid}: source offsets/joiners do not reconstruct text")

    accepted = read(DATA / "processed/chunks_legal.jsonl")
    decision_path = DATA / "review/accepted_chunk_decisions_full_2026-10-24.jsonl"
    decision_rows = read(decision_path) if decision_path.exists() else []
    decisions = {row["chunk_id"]: row for row in decision_rows}
    if len(decisions) != len(decision_rows):
        errors.append("duplicate full-corpus acceptance decision")
    candidates_by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    accepted_ids = set()
    for chunk in accepted:
        cid = chunk.get("chunk_id")
        source = candidates_by_id.get(cid)
        if cid in accepted_ids or chunk.get("quality_status") != "accepted" or not source:
            errors.append(f"{cid}: invalid or duplicate accepted candidate")
            continue
        accepted_ids.add(cid)
        if any(chunk.get(field) != source.get(field) for field in
               ("document_id", "version_id", "chunk_type", "article_number",
                "clause", "point", "text", "source_spans")):
            errors.append(f"{cid}: accepted chunk differs from source candidate")
        decision = decisions.get(cid)
        if decision:
            candidate_hash = hashlib.sha256(json.dumps(source, ensure_ascii=False, sort_keys=True,
                                                       separators=(",", ":")).encode()).hexdigest()
            if (decision.get("candidate_record_sha256") != candidate_hash
                    or decision.get("candidate_text_sha256") != hashlib.sha256(source["text"].encode()).hexdigest()
                    or decision.get("attestation_id") != chunk.get("owner_attestation_id")
                    or decision.get("resolved_review_reason") != source.get("review_reason")
                    or chunk.get("resolved_review_reason") != source.get("review_reason")
                    or chunk.get("review_reason") is not None):
                errors.append(f"{cid}: acceptance decision or review resolution mismatch")
        elif source.get("review_reason") or chunk.get("owner_attestation_id"):
            errors.append(f"{cid}: missing acceptance decision for reviewed candidate")
    if set(decisions) - accepted_ids:
        errors.append(f"{len(set(decisions) - accepted_ids)} acceptance decisions have no corpus chunk")
    if set(by_unit) != set(units):
        errors.append(f"{len(set(units) - set(by_unit))} article units have no candidate chunks")
    for unit_id, group in by_unit.items():
        unit = units[unit_id]
        kinds = [x["chunk_type"] for x in group]
        if kinds != ["article_candidate"]:
            clauses = [x["clause"] for x in group if x["chunk_type"] == "clause_candidate"]
            if not kinds or kinds[0] != "article_intro" or kinds[1:] != ["clause_candidate"] * len(clauses):
                errors.append(f"{unit_id}: expected intro followed by clauses")
            if clauses != [str(i) for i in range(1, len(clauses) + 1)]:
                errors.append(f"{unit_id}: clause sequence is not 1..N")
        source = []
        cursor = 0
        for span in unit["source_spans"]:
            length = span["clean_char_end"] - span["clean_char_start"]
            source.append((span["file_id"], span["page_number"],
                           span["clean_char_start"], span["clean_char_end"], cursor))
            cursor += length
        intervals = []
        for chunk in group:
            for span in chunk["source_spans"]:
                match = next((part for part in source if part[0] == span["file_id"]
                              and part[1] == span["page_number"]
                              and part[2] <= span["clean_char_start"] < span["clean_char_end"] <= part[3]), None)
                if not match:
                    errors.append(f"{chunk['chunk_id']}: span outside source unit")
                    continue
                intervals.append((match[4] + span["clean_char_start"] - match[2],
                                  match[4] + span["clean_char_end"] - match[2]))
        for chunk in group:
            for excluded in chunk.get("excluded_source_spans", []):
                match = next((part for part in source if part[0] == excluded.get("file_id")
                              and part[1] == excluded.get("page_number")
                              and part[2] <= excluded.get("clean_char_start", -1)
                              < excluded.get("clean_char_end", -1) <= part[3]), None)
                if not match:
                    errors.append(f"{unit_id}: excluded span outside source unit")
                    continue
                page_text = pages[(excluded["file_id"], excluded["page_number"])]["text"]
                actual = page_text[excluded["clean_char_start"]:excluded["clean_char_end"]]
                reason = excluded.get("reason")
                if (actual != excluded.get("text") or
                    not ((reason == "gazette_header" and actual.startswith("CÔNG BÁO/Số")
                          and excluded["clean_char_start"] == 0) or
                         (reason == "final_signature" and actual.startswith("CHỦ TỊCH QUỐC HỘI\n")
                          and excluded["clean_char_end"] == len(page_text)))):
                    errors.append(f"{unit_id}: invalid documented exclusion")
                intervals.append((match[4] + excluded["clean_char_start"] - match[2],
                                  match[4] + excluded["clean_char_end"] - match[2]))
        intervals.sort()
        previous = 0
        for start, end in intervals:
            if start != previous:
                errors.append(f"{unit_id}: gap or duplicate source coverage at offset {previous}")
                break
            previous = end
        if previous < cursor:
            warnings["units_with_uncovered_tail"] += 1

    for key, page in pages.items():
        intervals = sorted(covered[key])
        mask = bytearray(len(page["text"]))
        for start, end, cid in intervals:
            if any(mask[start:end]):
                errors.append(f"{cid}: duplicate page source coverage")
            mask[start:end] = b"\x01" * (end - start)
        warnings["uncovered_nonspace_chars"] += sum(not mask[i] and not char.isspace()
                                                     for i, char in enumerate(page["text"]))
    return chunks, errors, warnings, len(paths), len(by_unit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chunk-id", help="Display one exact candidate chunk and its source spans")
    parser.add_argument("--full-text", action="store_true", help="Show complete text for long --chunk-id results")
    args = parser.parse_args()
    chunks, errors, warnings, file_count, unit_count = check()
    if errors:
        for error in errors[:15]:
            print("FAIL:", error)
        print(f"FAIL: {len(errors)} structural/provenance errors")
        raise SystemExit(1)
    print(f"PASS: {file_count} files, {len(chunks)} chunks, {unit_count} article units")
    print("WARN:", ", ".join(f"{key}={value}" for key, value in sorted(warnings.items())))
    if args.chunk_id:
        matches = [chunk for chunk in chunks if chunk["chunk_id"] == args.chunk_id]
        if not matches:
            raise SystemExit(f"Unknown chunk_id: {args.chunk_id}")
        chunk = matches[0]
        files = {row["file_id"]: row for row in read(DATA / "manifests/files.jsonl")}
        display = {**chunk, "source_spans": [
            {**span, "source_relative_path": files[span["file_id"]]["source_relative_path"]}
            for span in chunk["source_spans"]]}
        if len(chunk["text"]) <= 8000 or args.full_text:
            print(json.dumps(display, ensure_ascii=False, indent=2))
        else:
            print(json.dumps({k: v for k, v in display.items() if k != "text"},
                             ensure_ascii=False, indent=2))
            print(f"text: {len(chunk['text'])} chars (use --full-text to display)")


if __name__ == "__main__":
    main()
