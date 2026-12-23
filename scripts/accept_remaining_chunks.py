#!/usr/bin/env python3
"""Freeze all remaining candidate chunks after the owner's explicit review attestation."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CORPUS = DATA / "processed/chunks_legal.jsonl"
DECISIONS = DATA / "review/accepted_chunk_decisions_full_2026-10-24.jsonl"
HISTORY = DATA / "review/history"
ATTESTATION = "owner_confirmed_all_6398_remaining_chunks_2026-10-24"


def digest(value):
    return hashlib.sha256(value).hexdigest()


def canonical(row):
    return json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner-attested-all", action="store_true", required=True)
    args = parser.parse_args()
    old_manifest = json.loads((DATA / "manifests/corpus_manifest.json").read_text())
    if old_manifest["status"] != "READY_FOR_CV02" or digest(CORPUS.read_bytes()) != old_manifest["corpus_input_sha256"]:
        raise ValueError("Current accepted corpus differs from its frozen manifest")
    accepted = {row["chunk_id"]: row for row in rows(CORPUS)}
    if len(accepted) != 7 or old_manifest["accepted_chunk_count"] != 7:
        raise ValueError("Expected the previously reviewed 7-chunk corpus")
    if DECISIONS.exists():
        raise FileExistsError(DECISIONS)
    candidates = [row for path in sorted((DATA / "interim/chunks_by_document").glob("*.jsonl"))
                  for row in rows(path)]
    ids = [row["chunk_id"] for row in candidates]
    if len(candidates) != 6405 or len(set(ids)) != 6405 or not set(accepted) <= set(ids):
        raise ValueError("Candidate count, uniqueness or prior acceptance changed")

    corpus, decisions = [], []
    for candidate in candidates:
        cid = candidate["chunk_id"]
        if cid in accepted:
            corpus.append(accepted[cid])
            continue
        row = {**candidate,
               "quality_status": "accepted", "review_reason": None,
               "resolved_review_reason": candidate.get("review_reason"),
               "verification_status": "owner_attested_source_text_and_boundary_article_status_unverified",
               "acceptance_scope": "source_text_and_chunk_boundary_only",
               "article_legal_status": "unverified", "owner_attestation_id": ATTESTATION}
        corpus.append(row)
        decisions.append({
            "chunk_id": cid, "document_id": candidate["document_id"],
            "candidate_record_sha256": digest(canonical(candidate)),
            "candidate_text_sha256": digest(candidate["text"].encode()),
            "resolved_review_reason": candidate.get("review_reason"),
            "decision": "accepted_from_owner_attestation",
            "attestation_id": ATTESTATION,
            "reviewed_on": "2026-10-24",
            "scope": "source_text_and_chunk_boundary_only",
            "article_legal_status": "unverified",
            "independent_content_qa": "not_verified",
        })
    if len(decisions) != 6398:
        raise ValueError("Expected exactly 6398 new decisions")

    HISTORY.mkdir(parents=True, exist_ok=True)
    for src, backup in [
        (CORPUS, HISTORY / "chunks_legal_before_full_accept_20261024.jsonl"),
        (DATA / "manifests/corpus_manifest.json", HISTORY / "corpus_manifest_before_full_accept_20261024.json"),
        (DATA / "reports/input_validation.md", HISTORY / "input_validation_before_full_accept_20261024.md"),
    ]:
        if backup.exists():
            raise FileExistsError(backup)
        shutil.copy2(src, backup)
    DECISIONS.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in decisions))
    temporary = CORPUS.with_suffix(".jsonl.tmp")
    temporary.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in corpus))
    temporary.replace(CORPUS)
    print(f"accepted={len(corpus)} new_decisions={len(decisions)} corpus_sha256={digest(CORPUS.read_bytes())}")


if __name__ == "__main__":
    main()
